<?php
declare(strict_types=1);
if(realpath($_SERVER['SCRIPT_FILENAME']??'')===__FILE__){http_response_code(404);exit;}
ini_set('display_errors','0');
const TK_LANGS=['en','ru','fa','hi','id','vi','ar'];
const TK_STATUSES=['new','processing','clarification','proposal_prepared','proposal_sent','negotiation','contract','closed'];
const TK_PRODUCTS=['wheat-3','wheat-4','feed-wheat','barley','corn','chickpeas','peas','red-lentils','green-lentils','whole-coriander','split-coriander','oil-coriander','flax','other-oilseeds','refined-sunflower-oil','unrefined-sunflower-oil','bottled-sunflower-oil'];
const TK_TRANSPORT=['container','hopper','fibc','bag','bulk','wagon','truck','ship'];
const TK_MEDIA_FIELDS=['photo','document'];
const TK_TEXT_FIELDS=['title','description','photo_alt','seo_title','seo_description','route_note','document_label'];
function tk_inside(string $path,string $root): bool {return $path===$root||str_starts_with($path,rtrim($root,DIRECTORY_SEPARATOR).DIRECTORY_SEPARATOR);}
function tk_https(): bool{return !empty($_SERVER['HTTPS'])&&$_SERVER['HTTPS']!=='off';}
function tk_http_headers(): void {
    header('X-Content-Type-Options: nosniff');header('X-Frame-Options: DENY');header('Referrer-Policy: strict-origin-when-cross-origin');
}
function tk_private_subdir(string $name): string {
    if(!in_array($name,['uploads','media','backups','sessions'],true))throw new RuntimeException('Unsafe storage directory');
    $path=tk_private().'/'.$name;
    if(is_link($path))throw new RuntimeException('Unsafe storage directory');
    if(!is_dir($path)&&!@mkdir($path,0700,true)&&!is_dir($path))throw new RuntimeException('Storage directory unavailable');
    @chmod($path,0700);return $path;
}
function tk_private(): string {
    $path=getenv('TK_PRIVATE_DIR') ?: dirname(__DIR__,3).'/tkgroup_private';
    // Reject paths in the webroot BEFORE creating any directory; canonicalize the
    // nearest existing ancestor to detect symlink aliases and traversal.
    if(!str_starts_with($path,DIRECTORY_SEPARATOR)||preg_match('~(?:^|/)\.\.(?:/|$)~',$path))throw new RuntimeException('Private storage requires absolute path');
    $path=rtrim($path,DIRECTORY_SEPARATOR);if($path==='')throw new RuntimeException('Unsafe root storage path');$docRoot=$_SERVER['DOCUMENT_ROOT']??'';$document=((is_string($docRoot)&&$docRoot!=='')?realpath($docRoot):false)?:realpath(dirname(__DIR__,2));
    $probe=$path;$suffix=[];
    while(!file_exists($probe)&&!is_link($probe)){array_unshift($suffix,basename($probe));$parent=dirname($probe);if($parent===$probe)throw new RuntimeException('Invalid storage path');$probe=$parent;}
    $ancestor=realpath($probe);if(!$ancestor)throw new RuntimeException('Invalid storage path');
    $resolved=$suffix?rtrim($ancestor,'/').'/'.implode('/',$suffix):$ancestor;
    if($document&&(tk_inside($resolved,$document)||tk_inside($document,$resolved)))throw new RuntimeException('Private storage must be a separate private directory');
    if(!is_dir($resolved)&&!@mkdir($resolved,0700,true)&&!is_dir($resolved))throw new RuntimeException('Private storage unavailable');
    $resolved=realpath($resolved);if(!$resolved||($document&&(tk_inside($resolved,$document)||tk_inside($document,$resolved))))throw new RuntimeException('Unsafe storage path');
    @chmod($resolved,0700);return $resolved;
}
function tk_db(): PDO {
    static $db=null; if($db) return $db;
    $path=tk_private(); if(is_link($path.'/tkgroup.sqlite'))throw new RuntimeException('Unsafe database path'); $db=new PDO('sqlite:'.$path.'/tkgroup.sqlite',null,null,[PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION,PDO::ATTR_DEFAULT_FETCH_MODE=>PDO::FETCH_ASSOC]);
    $db->exec('PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON; PRAGMA busy_timeout=5000;');
    $db->exec("CREATE TABLE IF NOT EXISTS requests(id INTEGER PRIMARY KEY,reference TEXT NOT NULL UNIQUE,kind TEXT NOT NULL,created TEXT NOT NULL,language TEXT NOT NULL,source TEXT,ip_hash TEXT,status TEXT NOT NULL DEFAULT 'new',payload TEXT NOT NULL,attachment TEXT,attachment_name TEXT);
      CREATE INDEX IF NOT EXISTS idx_requests_status ON requests(status,created);
      CREATE INDEX IF NOT EXISTS idx_requests_ip ON requests(ip_hash,created);
      CREATE TABLE IF NOT EXISTS activity(id INTEGER PRIMARY KEY,request_id INTEGER NOT NULL REFERENCES requests(id) ON DELETE CASCADE,created TEXT NOT NULL,actor TEXT NOT NULL,action TEXT NOT NULL,comment TEXT);
      CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,username TEXT NOT NULL UNIQUE,password_hash TEXT NOT NULL,role TEXT NOT NULL,active INTEGER NOT NULL DEFAULT 1);
      CREATE TABLE IF NOT EXISTS content(id INTEGER PRIMARY KEY,language TEXT NOT NULL,page TEXT NOT NULL,field TEXT NOT NULL,value TEXT NOT NULL,updated TEXT NOT NULL,UNIQUE(language,page,field));
      CREATE TABLE IF NOT EXISTS outbox(id INTEGER PRIMARY KEY,request_id INTEGER NOT NULL REFERENCES requests(id),recipient TEXT,kind TEXT NOT NULL,created TEXT NOT NULL,state TEXT NOT NULL DEFAULT 'pending');
      CREATE TABLE IF NOT EXISTS throttle(key TEXT PRIMARY KEY,window INTEGER NOT NULL,attempts INTEGER NOT NULL);
      CREATE TABLE IF NOT EXISTS request_dedupe(fingerprint TEXT PRIMARY KEY,reference TEXT NOT NULL,expires INTEGER NOT NULL);
      CREATE INDEX IF NOT EXISTS idx_dedupe_expires ON request_dedupe(expires);
      CREATE TABLE IF NOT EXISTS media(id TEXT PRIMARY KEY,filename TEXT NOT NULL UNIQUE,mime TEXT NOT NULL,bytes INTEGER NOT NULL,sha256 TEXT NOT NULL,created TEXT NOT NULL,actor TEXT NOT NULL,original_name TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS content_history(id INTEGER PRIMARY KEY,language TEXT NOT NULL,page TEXT NOT NULL,field TEXT NOT NULL,action TEXT NOT NULL,created TEXT NOT NULL,actor TEXT NOT NULL);");
    @chmod($path.'/tkgroup.sqlite',0600); return $db;
}
function tk_config(): array {
    $path=tk_private().'/config.php';if(is_link($path))throw new RuntimeException('Unsafe config path');$x=is_file($path)?require $path:[];
    return is_array($x)?$x:[];
}
function tk_secret(): string {
    $path=tk_private().'/.secret';if(is_link($path))throw new RuntimeException('Unsafe secret path');if(!is_file($path)){ $f=@fopen($path,'x');if($f){fwrite($f,bin2hex(random_bytes(32)));fclose($f);@chmod($path,0600);}}
    $s=@file_get_contents($path);if(!is_string($s)||strlen($s)<32)throw new RuntimeException('Secret unavailable');return $s;
}
function tk_ip(): string{return hash_hmac('sha256',$_SERVER['REMOTE_ADDR']??'unknown',tk_secret());}
function tk_rate(PDO $db,string $key,int $max,int $period): bool {
    $now=time();
    // Atomic write avoids deferred SQLite read/write transaction races.
    $s=$db->prepare('INSERT INTO throttle(key,window,attempts) VALUES(?,?,1)
      ON CONFLICT(key) DO UPDATE SET window=CASE WHEN throttle.window<=? THEN excluded.window ELSE throttle.window END,
      attempts=CASE WHEN throttle.window<=? THEN 1 ELSE throttle.attempts+1 END
      WHERE throttle.window<=? OR throttle.attempts<?');
    $s->execute([$key,$now,$now-$period,$now-$period,$now-$period,$max]);$ok=$s->rowCount()>0;
    // Keep bounded storage, but never expire an active daily rate window.
    if(random_int(1,100)===1){$db->prepare('DELETE FROM throttle WHERE window<?')->execute([$now-172800]);}
    return $ok;
}
function tk_catalog(): array {
    static $catalog=null;if($catalog!==null)return $catalog;
    $catalog=json_decode((string)file_get_contents(dirname(__DIR__).'/assets/catalog.json'),true,512,JSON_THROW_ON_ERROR);
    if(!is_array($catalog)||!is_array($catalog['pages']??null))throw new RuntimeException('Invalid catalogue');return $catalog;
}
function tk_page(string $language,string $page): bool {return in_array($language,TK_LANGS,true)&&in_array($page,tk_catalog()['pages'],true);}
function tk_allowed_content_field(string $page,string $field): bool {
    if(!in_array($page,tk_catalog()['pages'],true))return false;
    if(in_array($field,['title','description','seo_title','seo_description','document_label','document'],true))return true;
    // The generated English template defines structural ownership for every
    // locale. Positional legacy spec_N records remain compatible, but a field
    // with no real slot can no longer be accepted as a successful publication.
    static $templates=[];
    if(!array_key_exists($page,$templates)){
        $filename=dirname(__DIR__).'/en/'.($page!==''?$page.'/':'').'index.html';
        $templates[$page]=is_file($filename)?(string)file_get_contents($filename):'';
    }
    $html=$templates[$page];
    if(str_starts_with($page,'products/')){
        if(in_array($field,['photo','photo_alt'],true))return str_contains($html,'data-cms-field="photo"');
        if(preg_match('/^spec_(?:[0-9]|1[0-3])$/D',$field))return str_contains($html,'data-cms-field="'.$field.'"');
    }
    return (str_starts_with($page,'markets/')||str_starts_with($page,'logistics/'))&&$field==='route_note'&&str_contains($html,'data-cms-field="route_note"');
}
function tk_media_url(string $id): string{return '/TK-Group/media.php?id='.$id;}
function tk_media_id(string $url): ?string{return preg_match('~^/TK-Group/media\.php\?id=([a-f0-9]{40})$~D',$url,$m)?$m[1]:null;}
function tk_public_media_record(PDO $db,string $id,?string $expectedField=null): ?array {
    if(!preg_match('/^[a-f0-9]{40}$/D',$id)||($expectedField!==null&&!in_array($expectedField,TK_MEDIA_FIELDS,true)))return null;
    $s=$db->prepare('SELECT * FROM media WHERE id=?');$s->execute([$id]);$row=$s->fetch();if(!$row)return null;
    $extensions=['image/webp'=>'webp','image/jpeg'=>'jpg','image/png'=>'png','application/pdf'=>'pdf'];
    $mime=$row['mime'];if(!isset($extensions[$mime])||$row['filename']!==$id.'.'.$extensions[$mime])return null;
    $field=$mime==='application/pdf'?'document':'photo';if($expectedField!==null&&$field!==$expectedField)return null;
    $refs=$db->prepare('SELECT language,page,field FROM content WHERE value=? AND field=?');$refs->execute([tk_media_url($id),$field]);
    $published=false;foreach($refs as $ref)if(tk_page($ref['language'],$ref['page'])&&tk_allowed_content_field($ref['page'],$field)){$published=true;break;}
    if(!$published)return null;
    $path=tk_private_subdir('media').'/'.$row['filename'];
    if(is_link($path)||!is_file($path)||filesize($path)!==(int)$row['bytes']||hash_file('sha256',$path)!==$row['sha256'])return null;
    $row['private_path']=$path;return $row;
}
function tk_clean_filename(string $name): string {
    $name=basename(str_replace('\\','/',$name));$name=preg_replace('/[\x00-\x1f\x7f]/','',$name)??'';
    if(!preg_match('//u',$name))return 'file';
    // Avoid slicing through a UTF-8 multibyte character.
    if(strlen($name)>200)$name=preg_replace('/^(.{1,80}).*$/us','$1',$name)??'file';
    return $name!==''?$name:'file';
}
function tk_validate_upload(array $f,int $max,array $mimes): array {
    if(($f['error']??-1)!==UPLOAD_ERR_OK||!isset($f['tmp_name'],$f['name'])||!is_string($f['tmp_name'])||!is_string($f['name'])||!is_int($f['size']??null)||$f['size']>$max||$f['size']<5||!is_uploaded_file($f['tmp_name']))throw new InvalidArgumentException('attachment');
    $mime=(new finfo(FILEINFO_MIME_TYPE))->file($f['tmp_name']);
    if(!is_string($mime)||!in_array($mime,$mimes,true))throw new InvalidArgumentException('attachment_type');
    if($mime==='application/pdf'&&file_get_contents($f['tmp_name'],false,null,0,5)!=='%PDF-')throw new InvalidArgumentException('attachment_type');
    if(str_starts_with($mime,'image/')){
        $size=@getimagesize($f['tmp_name']);if(!$size||($size['mime']??'')!==$mime||$size[0]<100||$size[1]<100||$size[0]>6000||$size[1]>6000||$size[0]*$size[1]>18000000)throw new InvalidArgumentException('Image dimensions invalid');
    }
    return ['mime'=>$mime,'size'=>$f['size'],'name'=>tk_clean_filename($f['name']),'sha256'=>hash_file('sha256',$f['tmp_name'])];
}
function tk_content(PDO $db,string $language,string $page): array {
    $s=$db->prepare('SELECT field,value FROM content WHERE language=? AND page=?');$s->execute([$language,$page]);$result=[];
    foreach($s as $row){$field=$row['field'];$value=$row['value'];if(!tk_allowed_content_field($page,$field))continue;
       if(in_array($field,TK_MEDIA_FIELDS,true)){ $id=tk_media_id($value);if($id===null||tk_public_media_record($db,$id,$field)===null)continue;}
       $result[$field]=$value;}
    return $result;
}
function tk_h(string $s): string{return htmlspecialchars($s,ENT_QUOTES|ENT_SUBSTITUTE,'UTF-8');}
function tk_post(string $key,int $max=240): string {
    $v=$_POST[$key]??''; if(!is_string($v)) throw new InvalidArgumentException('invalid_field');
    $v=trim($v);if(strlen($v)>$max||!preg_match('//u',$v)||str_contains($v,"\0"))throw new InvalidArgumentException('invalid_field');return $v;
}
function tk_json(array $p,int $code=200): never {http_response_code($code);header('Content-Type: application/json; charset=utf-8');header('Cache-Control: no-store');echo json_encode($p,JSON_UNESCAPED_UNICODE|JSON_UNESCAPED_SLASHES|JSON_INVALID_UTF8_SUBSTITUTE);exit;}
function tk_same_origin(): bool {
    if(($_SERVER['HTTP_SEC_FETCH_SITE']??'')==='cross-site')return false;
    if(empty($_SERVER['HTTP_ORIGIN'])) return true;
    $origin=parse_url($_SERVER['HTTP_ORIGIN']);$host=strtolower($_SERVER['HTTP_HOST']??'');
    return is_array($origin)&&in_array($origin['scheme']??'',['http','https'],true)&&((empty($_SERVER['HTTPS'])||$_SERVER['HTTPS']==='off')||($origin['scheme']??'')==='https')&&strtolower(($origin['host']??'').(isset($origin['port'])?':'.$origin['port']:''))===$host;
}
function tk_log(Throwable $e): void {error_log('TK GROUP: '.get_class($e).' (operation failed)');}
