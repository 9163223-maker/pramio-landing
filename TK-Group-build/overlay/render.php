<?php
declare(strict_types=1);
require __DIR__.'/ops/bootstrap.php';
require __DIR__.'/ops/cms.php';
tk_http_headers();
if(!in_array($_SERVER['REQUEST_METHOD']??'GET',['GET','HEAD'],true)){header('Allow: GET, HEAD');http_response_code(405);exit;}
$path=parse_url($_SERVER['REQUEST_URI']??'',PHP_URL_PATH);
$root=in_array($path,['/TK-Group/','/TK-Group/index.html'],true);
if($root){$lang='__TK_DEFAULT_LOCALE__';$page='';}
elseif(is_string($path)&&preg_match('~^/TK-Group/(en|ru|fa|hi|id|vi|ar)/((?:[a-z0-9-]+/)*)(?:index\.html)?$~D',$path,$parts)){$lang=$parts[1];$page=rtrim($parts[2],'/');}
else{http_response_code(404);exit;}
try{
    if(!tk_page($lang,$page)){http_response_code(404);exit;}
    $file=$root?__DIR__.'/index.html':__DIR__.'/'.$lang.'/'.($page!==''?$page.'/':'').'index.html';
    if(!is_file($file)){http_response_code(404);exit;}
    $html=file_get_contents($file);if(!is_string($html))throw new RuntimeException('Page read failed');
    // Static template stays byte-identical when there are no authorized CMS
    // records; the same server renderer owns HTML and browser-visible content.
    try{$html=tk_cms_render($html,tk_cms_plan(tk_content(tk_db(),$lang,$page)));}catch(Throwable $e){tk_log($e);}
    header('Content-Type: text/html; charset=utf-8');header('Cache-Control: no-cache');
    if(($_SERVER['REQUEST_METHOD']??'GET')!=='HEAD')echo $html;
}catch(Throwable $e){tk_log($e);http_response_code(503);}
