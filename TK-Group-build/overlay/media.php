<?php
declare(strict_types=1);
require __DIR__.'/ops/bootstrap.php';
tk_http_headers();header('Cache-Control: no-store');header('X-Robots-Tag: noindex');
if(!in_array($_SERVER['REQUEST_METHOD']??'GET',['GET','HEAD'],true)){header('Allow: GET, HEAD');http_response_code(405);exit;}
$id=$_GET['id']??'';if(!is_string($id)||!preg_match('/^[a-f0-9]{40}$/D',$id)){http_response_code(404);exit;}
try{
    // Only explicitly published CMS assets are accessible, never private RFQs.
    $db=tk_db();$s=$db->prepare("SELECT m.* FROM media m WHERE m.id=? AND EXISTS(SELECT 1 FROM content c WHERE c.value=? AND c.field IN ('photo','document'))");
    $s->execute([$id,tk_media_url($id)]);$row=$s->fetch();
    if(!$row||!in_array($row['mime'],['image/webp','image/jpeg','image/png','application/pdf'],true)||!preg_match('/^[a-f0-9]{40}\\.(?:webp|jpg|png|pdf)$/D',$row['filename'])){http_response_code(404);exit;}
    $path=tk_private_subdir('media').'/'.$row['filename'];
    if(is_link($path)||!is_file($path)||filesize($path)!==(int)$row['bytes']||hash_file('sha256',$path)!==$row['sha256']){http_response_code(404);exit;}
    header('Content-Type: '.$row['mime']);header('Content-Length: '.(int)$row['bytes']);
    if($row['mime']==='application/pdf'){header('Content-Disposition: attachment; filename="document.pdf"');header("Content-Security-Policy: sandbox");}
    if(($_SERVER['REQUEST_METHOD']??'GET')!=='HEAD')readfile($path);
}catch(Throwable $e){tk_log($e);http_response_code(503);}
