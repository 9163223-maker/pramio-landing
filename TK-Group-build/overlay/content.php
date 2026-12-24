<?php
declare(strict_types=1);
require __DIR__.'/ops/bootstrap.php';
header('X-Robots-Tag: noindex, nofollow');
if(($_SERVER['REQUEST_METHOD']??'GET')!=='GET')tk_json(['ok'=>false],405);
$lang=$_GET['lang']??'';$page=$_GET['page']??'';
if(!is_string($lang)||!is_string($page)||!in_array($lang,TK_LANGS,true)||strlen($page)>120||!preg_match('~^[a-z0-9/-]*$~D',$page))tk_json(['ok'=>false],400);
try{$db=tk_db();$s=$db->prepare('SELECT field,value FROM content WHERE language=? AND page=?');$s->execute([$lang,$page]);$r=[];foreach($s as $row)$r[$row['field']]=$row['value'];tk_json(['ok'=>true,'content'=>$r]);}
catch(Throwable $e){tk_json(['ok'=>false],503);}
