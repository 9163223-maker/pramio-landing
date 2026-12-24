<?php
// Disposable PHP development-server router mirroring the deployed localized
// page .htaccess RewriteRule. This file is not packaged in public_html.
$path=parse_url($_SERVER['REQUEST_URI'],PHP_URL_PATH);
if(is_string($path)&&(in_array($path,['/TK-Group/','/TK-Group/index.html'],true)||preg_match('~^/TK-Group/(en|ru|fa|hi|id|vi|ar)/(?:[a-z0-9-]+/)*(?:index\.html)?$~D',$path))){
 require $_SERVER['DOCUMENT_ROOT'].'/TK-Group/render.php';return true;
}
return false;
