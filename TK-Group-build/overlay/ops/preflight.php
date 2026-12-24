<?php
declare(strict_types=1);
if(PHP_SAPI!=='cli'){http_response_code(404);exit;}
require __DIR__.'/bootstrap.php';
$checks=[];$checks['php_82']=version_compare(PHP_VERSION,'8.2','>=');
foreach(['pdo_sqlite','sqlite3','fileinfo','session'] as $ext)$checks['extension_'.$ext]=extension_loaded($ext);
try {
  $p=tk_private();$checks['private_storage_writable']=is_writable($p);
  $checks['private_sessions_writable']=is_writable(tk_private_subdir('sessions'));
  $checks['private_uploads_writable']=is_writable(tk_private_subdir('uploads'));
  $checks['private_media_writable']=is_writable(tk_private_subdir('media'));
  $checks['database_integrity']=tk_db()->query('PRAGMA quick_check')->fetchColumn()==='ok';
  $checks['active_admin']=(int)tk_db()->query("SELECT COUNT(*) FROM users WHERE role='admin' AND active=1")->fetchColumn()>0;
  $cfg=tk_config();
  $checks['manager_email_configured']=(bool)filter_var(getenv('TK_MANAGER_EMAIL')?:($cfg['manager_email']??''),FILTER_VALIDATE_EMAIL);
  $checks['sender_email_configured']=(bool)filter_var(getenv('TK_FROM_EMAIL')?:($cfg['from_email']??''),FILTER_VALIDATE_EMAIL);
} catch(Throwable $e){$checks['storage_and_database']=false;tk_log($e);}
$ok=!in_array(false,$checks,true);
echo json_encode(['ok'=>$ok,'checks'=>$checks,'manual_checks'=>['HTTPS','Apache access rules and mod_rewrite for CMS metadata','mail delivery','legal approval','native-language review']],JSON_PRETTY_PRINT|JSON_UNESCAPED_SLASHES)."\n";
exit($ok?0:1);
