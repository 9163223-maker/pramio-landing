<?php
declare(strict_types=1);
require __DIR__.'/ops/bootstrap.php';
tk_http_headers();header('Cache-Control: no-store');header('X-Robots-Tag: noindex');
if(!in_array($_SERVER['REQUEST_METHOD']??'GET',['GET','HEAD'],true)){header('Allow: GET, HEAD');http_response_code(405);exit;}
$id=$_GET['id']??'';if(!is_string($id)||!preg_match('/^[a-f0-9]{40}$/D',$id)){http_response_code(404);exit;}
try{
    // One exact authorization owner shared with CMS HTML and JSON.
    $row=tk_public_media_record(tk_db(),$id);
    if(!$row){http_response_code(404);exit;}
    $path=$row['private_path'];
    header('Content-Type: '.$row['mime']);header('Content-Length: '.(int)$row['bytes']);
    if($row['mime']==='application/pdf'){header('Content-Disposition: attachment; filename="document.pdf"');header("Content-Security-Policy: sandbox");}
    if(($_SERVER['REQUEST_METHOD']??'GET')!=='HEAD')readfile($path);
}catch(Throwable $e){tk_log($e);http_response_code(503);}
