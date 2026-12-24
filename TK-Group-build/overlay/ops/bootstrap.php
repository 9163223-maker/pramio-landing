<?php
declare(strict_types=1);
if(realpath($_SERVER['SCRIPT_FILENAME']??'')===__FILE__){http_response_code(404);exit;}
const TK_LANGS=['en','ru','fa','hi','id','vi','ar'];
const TK_STATUSES=['new','processing','clarification','proposal_prepared','proposal_sent','negotiation','contract','closed'];
const TK_PRODUCTS=['wheat-3','wheat-4','feed-wheat','barley','corn','chickpeas','peas','red-lentils','green-lentils','whole-coriander','split-coriander','oil-coriander','flax','other-oilseeds','refined-sunflower-oil','unrefined-sunflower-oil','bottled-sunflower-oil'];
const TK_TRANSPORT=['container','hopper','fibc','bag','bulk','wagon','truck','ship'];
function tk_private(): string {
    $path=getenv('TK_PRIVATE_DIR') ?: dirname(__DIR__,3).'/tkgroup_private';
    if (!is_dir($path) && !mkdir($path,0700,true) && !is_dir($path)) throw new RuntimeException('Private storage unavailable');
    $path=realpath($path); if (!$path) throw new RuntimeException('Private storage unavailable');
    $document=realpath($_SERVER['DOCUMENT_ROOT'] ?? dirname(__DIR__,2));
    if ($document && ($path===$document || str_starts_with($path,$document.DIRECTORY_SEPARATOR))) throw new RuntimeException('Private storage must be outside document root');
    @chmod($path,0700); return $path;
}
function tk_db(): PDO {
    static $db=null; if($db) return $db;
    $path=tk_private(); $db=new PDO('sqlite:'.$path.'/tkgroup.sqlite',null,null,[PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION,PDO::ATTR_DEFAULT_FETCH_MODE=>PDO::FETCH_ASSOC]);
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
      CREATE INDEX IF NOT EXISTS idx_dedupe_expires ON request_dedupe(expires);");
    @chmod($path.'/tkgroup.sqlite',0600); return $db;
}
function tk_config(): array {
    $path=tk_private().'/config.php';$x=is_file($path)?require $path:[];
    return is_array($x)?$x:[];
}
function tk_secret(): string {
    $path=tk_private().'/.secret';if(!is_file($path)){ $f=@fopen($path,'x');if($f){fwrite($f,bin2hex(random_bytes(32)));fclose($f);@chmod($path,0600);}}
    $s=@file_get_contents($path);if(!is_string($s)||strlen($s)<32)throw new RuntimeException('Secret unavailable');return $s;
}
function tk_ip(): string{return hash_hmac('sha256',$_SERVER['REMOTE_ADDR']??'unknown',tk_secret());}
function tk_rate(PDO $db,string $key,int $max,int $period): bool {
    $now=time(); $db->beginTransaction();
    try {$stmt=$db->prepare('SELECT window,attempts FROM throttle WHERE key=?');$stmt->execute([$key]);$r=$stmt->fetch();
        if(!$r||$r['window']<=$now-$period){$db->prepare('INSERT INTO throttle(key,window,attempts) VALUES(?,?,1) ON CONFLICT(key) DO UPDATE SET window=excluded.window,attempts=1')->execute([$key,$now]);$ok=true;}
        elseif((int)$r['attempts']>=$max){$ok=false;}
        else{$db->prepare('UPDATE throttle SET attempts=attempts+1 WHERE key=?')->execute([$key]);$ok=true;}
        $db->commit();return $ok;
    } catch(Throwable $e){$db->rollBack();throw $e;}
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
