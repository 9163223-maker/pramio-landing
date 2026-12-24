<?php
declare(strict_types=1);
if(realpath($_SERVER['SCRIPT_FILENAME']??'')===__FILE__){http_response_code(404);exit;}

// Country-level localization hint. No external lookup, IP storage, or
// user-supplied proxy headers. This is not authorization nor residency evidence.
function tk_geo_locale(string $country): string {
    static $map=null;
    if($map===null){
        $raw=@file_get_contents(__DIR__.'/locale-map.json');
        $decoded=is_string($raw)?json_decode($raw,true):null;
        $map=is_array($decoded)?$decoded:[];
    }
    $locale=$map[$country]??'en';
    return is_string($locale)&&in_array($locale,['ru','fa','hi','id','vi','ar','en'],true)?$locale:'en';
}
function tk_geo_country_code($country): ?string {
    if(!is_string($country))return null;$country=strtoupper(trim($country));
    return preg_match('/^[A-Z]{2}$/D',$country)&&!in_array($country,['ZZ','XX','EU','AP'],true)?$country:null;
}
function tk_geo_trusted_country(array $server): ?string {
    // These are server-generated module variables, NOT HTTP request headers.
    // Hosting must maintain the country variable per request (never a static spoof).
    foreach(['GEOIP_COUNTRY_CODE','MM_COUNTRY_CODE'] as $key){
        if(($country=tk_geo_country_code($server[$key]??null))!==null)return $country;
    }
    return null;
}
function tk_geo_ip_country(string $address,?string $dataDir=null): ?string {
    $packed=@inet_pton($address);
    if($packed===false)return null;
    if(strlen($packed)===16&&substr($packed,0,12)===str_repeat("\0",10)."\xff\xff"){
        $packed=substr($packed,12);$address=inet_ntop($packed);
    }
    // Loopback/private/link-local/documentation/other special addresses are not
    // a visitor country. If the host is behind a proxy, configure trusted
    // REMOTE_ADDR at the hosting layer instead of reading X-Forwarded-For here.
    if(!filter_var($address,FILTER_VALIDATE_IP,FILTER_FLAG_NO_PRIV_RANGE|FILTER_FLAG_NO_RES_RANGE))return null;
    $ipBytes=strlen($packed);$family=$ipBytes===4?4:($ipBytes===16?6:0);if(!$family)return null;
    $dir=$dataDir??(__DIR__.'/geoip');$path=$dir.'/ipv'.$family.'.bin';
    if(!is_file($path)||is_link($path))return null;
    $width=$ipBytes+2;$size=filesize($path);if(!$size||$size%$width!==0)return null;
    $file=@fopen($path,'rb');if(!$file)return null;
    try {
        $low=0;$high=intdiv($size,$width)-1;$match=null;
        // Data covers the complete IPv4/IPv6 address space with contiguous
        // ranges. Find the greatest start <= address using binary-safe strcmp.
        while($low<=$high){
            $mid=$low+intdiv($high-$low,2);
            if(fseek($file,$mid*$width)!==0)return null;
            $record=fread($file,$width);if(!is_string($record)||strlen($record)!==$width)return null;
            if(strcmp(substr($record,0,$ipBytes),$packed)<=0){$match=substr($record,$ipBytes);$low=$mid+1;}else{$high=$mid-1;}
        }
        return tk_geo_country_code($match);
    }finally{fclose($file);}
}
function tk_geo_result(array $server,?string $dataDir=null): array {
    $country=tk_geo_trusted_country($server);
    if($country!==null)return ['country'=>$country,'locale'=>tk_geo_locale($country),'source'=>'server'];
    $remote=$server['REMOTE_ADDR']??'';
    $country=is_string($remote)?tk_geo_ip_country($remote,$dataDir):null;
    return ['country'=>$country,'locale'=>$country===null?null:tk_geo_locale($country),'source'=>$country===null?'unavailable':'db-ip'];
}
