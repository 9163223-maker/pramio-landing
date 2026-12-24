<?php
declare(strict_types=1);
require __DIR__.'/ops/bootstrap.php';
require __DIR__.'/ops/geoip.php';
tk_http_headers();header('X-Robots-Tag: noindex, nofollow');
header('Cache-Control: private, no-store, max-age=0');
if(($_SERVER['REQUEST_METHOD']??'GET')!=='GET'){header('Allow: GET');tk_json(['country'=>null,'locale'=>null,'source'=>'unavailable'],405);}
try{
    $server=$_SERVER;
    // Some SAPI configurations expose trusted host module values as process
    // environment rather than SERVER; local_only never consults HTTP headers.
    foreach(['GEOIP_COUNTRY_CODE','MM_COUNTRY_CODE'] as $key)if(!isset($server[$key])){ $value=getenv($key,true);if(is_string($value))$server[$key]=$value; }
    tk_json(tk_geo_result($server));
}
catch(Throwable $e){tk_log($e);tk_json(['country'=>null,'locale'=>null,'source'=>'unavailable']);}
