<?php
declare(strict_types=1);
require __DIR__.'/ops/bootstrap.php';
tk_http_headers();header('X-Robots-Tag: noindex, nofollow');
if((int)($_SERVER['CONTENT_LENGTH']??0)>7*1024*1024)tk_json(['ok'=>false,'code'=>'too_large'],413);
if(($_SERVER['REQUEST_METHOD']??'GET')!=='POST'){header('Allow: POST');tk_json(['ok'=>false,'code'=>'method'],405);}
if(!tk_same_origin())tk_json(['ok'=>false,'code'=>'origin'],403);
$filepath=null;
try {
    if(tk_post('website')!=='')tk_json(['ok'=>false,'code'=>'invalid'],422);
    if(tk_post('consent')!=='1')tk_json(['ok'=>false,'code'=>'consent'],422);
    $kind=tk_post('kind');$language=tk_post('language');
    if(!in_array($kind,['buyer','supplier'],true)||!in_array($language,TK_LANGS,true))throw new InvalidArgumentException('kind');
    $required=['name','company','country','email','product','volume'];
    if($kind==='buyer')$required[]='destination';else $required[]='location';
    $keys=['name','company','country','email','phone','whatsapp','product','volume','requirements','packaging','transport','incoterms','destination','delivery_date','message','crop','price','vat','location','cleaning','rail'];
    $payload=[];foreach($keys as $key)$payload[$key]=tk_post($key,in_array($key,['message','requirements'],true)?12000:960);
    // Optional, stable market context is commercial interest only. Keeping
    // absent context out of the payload preserves existing clients' exact
    // request fingerprint and existing SQLite JSON schema.
    $market=tk_post('market_context',40);
    if($market!==''){
        if($kind!=='buyer'||!preg_match('/^[a-z0-9-]+$/D',$market)||!tk_page($language,'markets/'.$market))throw new InvalidArgumentException('market_context');
        $payload['market_context']=$market;
    }
    foreach($required as $key)if($payload[$key]==='')throw new InvalidArgumentException('required');
    if(!filter_var($payload['email'],FILTER_VALIDATE_EMAIL)||strlen($payload['email'])>254)throw new InvalidArgumentException('email');
    if(!in_array($payload['product'],TK_PRODUCTS,true)||!preg_match('/^\d{1,7}(?:\.\d{1,2})?$/D',$payload['volume'])||(float)$payload['volume']<=0||(float)$payload['volume']>1000000)throw new InvalidArgumentException('product_volume');
    if($payload['transport']!==''&&!in_array($payload['transport'],TK_TRANSPORT,true))throw new InvalidArgumentException('transport');
    if($payload['incoterms']!==''&&!in_array($payload['incoterms'],['EXW','FCA','FOB','CFR','CIF','CPT','CIP','DAP'],true))throw new InvalidArgumentException('incoterms');
    if(in_array($payload['incoterms'],['FOB','CFR','CIF'],true)&&!in_array($payload['transport'],['ship'],true))throw new InvalidArgumentException('incoterms_transport');
    if($payload['delivery_date']!==''){
      $part=explode('-',$payload['delivery_date']);
      if(!preg_match('/^\d{4}-\d{2}-\d{2}$/D',$payload['delivery_date'])||!checkdate((int)$part[1],(int)$part[2],(int)$part[0]))throw new InvalidArgumentException('date');
    }
    foreach(['vat','cleaning','rail'] as $key)if(!in_array($payload[$key],['','yes','no'],true))throw new InvalidArgumentException('option');
    if(!in_array($payload['packaging'],['','bag25','bag50','fibc','pallet','bulk','bottle5','custom'],true))throw new InvalidArgumentException('packaging');
    $db=tk_db();$ip=tk_ip();if(!tk_rate($db,'rfq:'.$ip,8,3600))tk_json(['ok'=>false,'code'=>'rate'],429);
    $ref=($kind==='buyer'?'RFQ':'SUP').'-'.gmdate('Ymd').'-'.strtoupper(bin2hex(random_bytes(5)));
    $name=null;$stored=null;$fileHash='';
    if(isset($_FILES['attachment'])&&is_array($_FILES['attachment'])&&($_FILES['attachment']['error']??UPLOAD_ERR_NO_FILE)!==UPLOAD_ERR_NO_FILE){
        $f=$_FILES['attachment'];$meta=tk_validate_upload($f,5*1024*1024,['application/pdf']);
        $fileHash=$meta['sha256'];$dir=tk_private_subdir('uploads');
        $stored=bin2hex(random_bytes(20)).'.pdf';$filepath=$dir.'/'.$stored;
        if(!move_uploaded_file($f['tmp_name'],$filepath))throw new RuntimeException('Upload failed');chmod($filepath,0600);
        $name=$meta['name'];
    }
    $now=gmdate('c');$source=tk_post('source',1500);
    // An exact payload retry within five minutes returns the original reference.
    // The HMAC avoids storing a second readable copy of contact details.
    $fingerprint=hash_hmac('sha256',json_encode([$kind,$language,$payload,$fileHash],JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR),tk_secret());
    $db->beginTransaction();
    $dedupe=$db->prepare('INSERT INTO request_dedupe(fingerprint,reference,expires) VALUES(?,?,?) ON CONFLICT(fingerprint) DO UPDATE SET reference=excluded.reference,expires=excluded.expires WHERE request_dedupe.expires<=?');
    $dedupe->execute([$fingerprint,$ref,time()+300,time()]);
    if(!$dedupe->rowCount()){
        $lookup=$db->prepare('SELECT reference FROM request_dedupe WHERE fingerprint=?');$lookup->execute([$fingerprint]);$existing=$lookup->fetchColumn();
        $db->rollBack();if($filepath&&is_file($filepath))@unlink($filepath);
        tk_json(['ok'=>true,'reference'=>$existing,'duplicate'=>true],200);
    }
    $db->prepare('DELETE FROM request_dedupe WHERE expires<=?')->execute([time()]);
    $db->prepare('INSERT INTO requests(reference,kind,created,language,source,ip_hash,payload,attachment,attachment_name) VALUES(?,?,?,?,?,?,?,?,?)')->execute([$ref,$kind,$now,$language,$source,$ip,json_encode($payload,JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR),$stored,$name]);
    $id=(int)$db->lastInsertId();$db->prepare('INSERT INTO activity(request_id,created,actor,action) VALUES(?,?,?,?)')->execute([$id,$now,'system','created']);
    $cfg=tk_config();$manager=getenv('TK_MANAGER_EMAIL')?:($cfg['manager_email']??'');
    foreach([['manager',$manager],['buyer',$payload['email']]] as [$role,$recipient]){
      if(filter_var($recipient,FILTER_VALIDATE_EMAIL))$db->prepare('INSERT INTO outbox(request_id,recipient,kind,created) VALUES(?,?,?,?)')->execute([$id,$recipient,$role,$now]);
    }
    $db->commit();$filepath=null;
    tk_json(['ok'=>true,'reference'=>$ref],201);
} catch(InvalidArgumentException $e){if(isset($db)&&$db->inTransaction())$db->rollBack();if($filepath&&is_file($filepath))@unlink($filepath);$code=$e->getMessage();if(!in_array($code,['kind','required','email','product_volume','transport','incoterms','incoterms_transport','date','option','packaging','attachment','attachment_type','invalid_field','market_context'],true))$code='validation';tk_json(['ok'=>false,'code'=>$code],422);}
catch(Throwable $e){if(isset($db)&&$db->inTransaction())$db->rollBack();if($filepath&&is_file($filepath))@unlink($filepath);tk_log($e);tk_json(['ok'=>false,'code'=>'unavailable'],503);}
