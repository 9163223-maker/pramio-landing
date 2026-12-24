<?php
declare(strict_types=1);
// Fallback for the exact lowercase entrance when mod_rewrite is unavailable.
$query=$_SERVER['QUERY_STRING']??'';
if(!is_string($query)||preg_match('/[\x00-\x1f\x7f]/',$query))$query='';
header('Location: /TK-Group/'.($query!==''?'?'.$query:''), true, 301);
exit;
