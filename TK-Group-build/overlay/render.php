<?php
declare(strict_types=1);
require __DIR__.'/ops/bootstrap.php';
tk_http_headers();
if(!in_array($_SERVER['REQUEST_METHOD']??'GET',['GET','HEAD'],true)){header('Allow: GET, HEAD');http_response_code(405);exit;}
$path=parse_url($_SERVER['REQUEST_URI']??'',PHP_URL_PATH);
if(!is_string($path)||!preg_match('~^/TK-Group/(en|ru|fa|hi|id|vi|ar)/((?:[a-z0-9-]+/)*)(?:index\\.html)?$~D',$path,$parts)){http_response_code(404);exit;}
$lang=$parts[1];$page=rtrim($parts[2],'/');
try{
    if(!tk_page($lang,$page)){http_response_code(404);exit;}
    $file=__DIR__.'/'.$lang.'/'.($page!==''?$page.'/':'').'index.html';
    if(!is_file($file)){http_response_code(404);exit;}
    $html=file_get_contents($file);if(!is_string($html))throw new RuntimeException('Page read failed');
    // Static HTML remains the authoritative baseline and fallback. Only known
    // metadata tags are replaced with escaped CMS text, keeping HTML5 and SVG intact.
    try{$content=tk_content(tk_db(),$lang,$page);}catch(Throwable $e){tk_log($e);$content=[];}
    $title=$content['seo_title']??'';$description=$content['seo_description']??'';
    if($title!==''){
        $safe=tk_h($title);$html=preg_replace_callback('~<title>[^<]*</title>~i',fn()=>'<title>'.$safe.'</title>',$html,1)??$html;
        $html=preg_replace_callback('~<meta property="og:title" content="[^"]*">~i',fn()=>'<meta property="og:title" content="'.$safe.'">',$html,1)??$html;
    }
    if($description!==''){
        $safe=tk_h($description);$html=preg_replace_callback('~<meta name="description" content="[^"]*">~i',fn()=>'<meta name="description" content="'.$safe.'">',$html,1)??$html;
        $html=preg_replace_callback('~<meta property="og:description" content="[^"]*">~i',fn()=>'<meta property="og:description" content="'.$safe.'">',$html,1)??$html;
    }
    header('Content-Type: text/html; charset=utf-8');header('Cache-Control: no-cache');
    if(($_SERVER['REQUEST_METHOD']??'GET')!=='HEAD')echo $html;
}catch(Throwable $e){tk_log($e);http_response_code(503);}
