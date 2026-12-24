<?php
declare(strict_types=1);
if(PHP_SAPI!=='cli'){http_response_code(404);exit;}
require __DIR__.'/bootstrap.php';
$user=$argv[1]??'';$password=getenv('TK_INITIAL_PASSWORD')?:'';
if(!preg_match('/^[a-zA-Z0-9._-]{3,40}$/D',$user)||strlen($password)<14||strlen($password)>72){fwrite(STDERR,"Usage: set TK_INITIAL_PASSWORD (14–72 bytes), php create-admin.php username\n");exit(1);}
$db=tk_db();$db->prepare("INSERT INTO users(username,password_hash,role) VALUES(?,?,'admin')")->execute([$user,password_hash($password,PASSWORD_DEFAULT)]);echo "Administrator created.\n";
