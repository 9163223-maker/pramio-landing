<?php
declare(strict_types=1);
require __DIR__.'/ops/bootstrap.php';
require __DIR__.'/ops/cms.php';
tk_http_headers();header('X-Robots-Tag: noindex, nofollow');
if(($_SERVER['REQUEST_METHOD']??'GET')!=='GET'){header('Allow: GET');tk_json(['ok'=>false],405);}
$lang=$_GET['lang']??'';$page=$_GET['page']??'';
if(!is_string($lang)||!is_string($page)||!in_array($lang,TK_LANGS,true)||strlen($page)>120||!preg_match('~^[a-z0-9/-]*$~D',$page))tk_json(['ok'=>false],400);
try{if(!tk_page($lang,$page))tk_json(['ok'=>false],404);$content=tk_content(tk_db(),$lang,$page);tk_json(['ok'=>true,'content'=>$content,'patches'=>tk_cms_plan($content)]);}
catch(Throwable $e){tk_log($e);tk_json(['ok'=>false],503);}
