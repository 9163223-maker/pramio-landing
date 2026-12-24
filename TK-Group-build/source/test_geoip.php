<?php
declare(strict_types=1);
require __DIR__.'/../TK-Group/ops/geoip.php';
function check(bool $condition,string $label): void {
    if(!$condition){fwrite(STDERR,"FAIL: ".$label."\n");exit(1);}
}
$known=[
 '1.6.0.0'=>'IN','1.32.233.0'=>'US','1.52.0.0'=>'VN','1.178.18.255'=>'ZA','1.178.19.0'=>'ID',
 '1.178.20.0'=>'AE','2.16.20.0'=>'RU','2.57.3.0'=>'IR',
 '2001:420:8f::'=>'IN','2001:470:36:1::'=>'ID','2001:470:1db::'=>'ZA','2001:470:3cf::'=>'AE',
 '2001:470:1814::'=>'RU','2001:470:1890::'=>'VN','2001:470:482d::'=>'IR',
 '::ffff:1.6.0.0'=>'IN','2.27.130.0'=>'KZ','2.57.149.0'=>'UZ','2001:470:1861::'=>'UZ','2001:470:18ba::'=>'KZ',
];
foreach($known as $address=>$expected)check(tk_geo_ip_country($address)===$expected,'DB-IP lookup '.$address.' '.$expected);
foreach(['127.0.0.1','::1','10.0.0.1','192.168.1.1','fc00::1','not-an-address','::ffff:10.0.0.1','192.88.99.0'] as $address)
 check(tk_geo_ip_country($address)===null,'private/unknown IP '.$address);
foreach(['RU'=>'ru','BY'=>'ru','KZ'=>'ru','UZ'=>'ru','KG'=>'ru','TJ'=>'ru','IR'=>'fa','IN'=>'hi','ID'=>'id','VN'=>'vi','AE'=>'ar','SA'=>'ar','MA'=>'ar','US'=>'en','ZA'=>'en'] as $country=>$locale)
 check(tk_geo_locale($country)===$locale,'country locale '.$country);
check(tk_geo_result(['REMOTE_ADDR'=>'1.6.0.0','HTTP_X_FORWARDED_FOR'=>'2.16.20.0','HTTP_CF_IPCOUNTRY'=>'RU','HTTP_GEOIP_COUNTRY_CODE'=>'RU'])===['country'=>'IN','locale'=>'hi','source'=>'db-ip'],'proxy request headers ignored');
check(tk_geo_result(['REMOTE_ADDR'=>'127.0.0.1','HTTP_X_REAL_IP'=>'2.16.20.0','HTTP_CF_IPCOUNTRY'=>'RU'])===['country'=>null,'locale'=>null,'source'=>'unavailable'],'local fallback not spoofed');
check(tk_geo_result(['REMOTE_ADDR'=>'127.0.0.1','GEOIP_COUNTRY_CODE'=>'IR'])===['country'=>'IR','locale'=>'fa','source'=>'server'],'trusted server country');
check(tk_geo_result(['REMOTE_ADDR'=>'1.6.0.0','MM_COUNTRY_CODE'=>'XX'])['country']==='IN','invalid server signal falls back to data');
check(tk_geo_result(['REMOTE_ADDR'=>'1.6.0.0'],__DIR__.'/missing')['locale']===null,'missing database fallback');
echo 'GeoIP IPv4/IPv6, country mapping, trusted server variables, untrusted headers, local and unavailable fallback PASS '.(count($known)+8+15+5)." assertions\n";
