<?php
declare(strict_types=1);
if(PHP_SAPI!=='cli'){http_response_code(404);exit;}
require __DIR__.'/bootstrap.php';
// Back up to a NEW directory beneath the protected private data directory.
$root=tk_private();$base=tk_private_subdir('backups');
if(!is_dir($base)&&!mkdir($base,0700,true))throw new RuntimeException('Backup directory unavailable');
if(is_link($base)||!is_dir($base))throw new RuntimeException('Unsafe backup directory');
$dir=$base.'/'.gmdate('Ymd-His').'-'.bin2hex(random_bytes(5));
if(!mkdir($dir,0700)||!mkdir($dir.'/uploads',0700)||!mkdir($dir.'/media',0700))throw new RuntimeException('Backup path unavailable');
try{
  tk_db();
  $src=new SQLite3($root.'/tkgroup.sqlite',SQLITE3_OPEN_READONLY);
  $src->busyTimeout(10000);
  $dest=new SQLite3($dir.'/tkgroup.sqlite',SQLITE3_OPEN_READWRITE|SQLITE3_OPEN_CREATE);
  if(!$src->backup($dest))throw new RuntimeException('SQLite backup failed');
  $src->close();$dest->close();chmod($dir.'/tkgroup.sqlite',0600);
  $db=new SQLite3($dir.'/tkgroup.sqlite',SQLITE3_OPEN_READONLY);
  if($db->querySingle('PRAGMA integrity_check')!=='ok')throw new RuntimeException('Snapshot integrity error');
  $files=['tkgroup.sqlite'];$rs=$db->query('SELECT DISTINCT attachment FROM requests WHERE attachment IS NOT NULL');
  while($row=$rs->fetchArray(SQLITE3_ASSOC)){
    $f=$row['attachment'];
    if(!preg_match('/^[a-f0-9]{40}\.pdf$/D',$f)||is_link($root.'/uploads/'.$f)||!is_file($root.'/uploads/'.$f)||!copy($root.'/uploads/'.$f,$dir.'/uploads/'.$f))throw new RuntimeException('Attachment missing or unsafe');
    chmod($dir.'/uploads/'.$f,0600);$files[]='uploads/'.$f;
  }
  $rs=$db->query('SELECT filename,bytes,sha256 FROM media');
  while($row=$rs->fetchArray(SQLITE3_ASSOC)){
    $f=$row['filename'];$srcMedia=$root.'/media/'.$f;$dstMedia=$dir.'/media/'.$f;
    if(!preg_match('/^[a-f0-9]{40}\.(?:pdf|png|webp|jpg)$/D',$f)||is_link($root.'/media')||is_link($srcMedia)||!is_file($srcMedia)||filesize($srcMedia)!==(int)$row['bytes']||hash_file('sha256',$srcMedia)!==$row['sha256']||!copy($srcMedia,$dstMedia)||hash_file('sha256',$dstMedia)!==$row['sha256'])throw new RuntimeException('CMS media missing or unsafe');
    chmod($dstMedia,0600);$files[]='media/'.$f;
  }
  $db->close();
  foreach(['.secret','config.php'] as $f)if(is_file($root.'/'.$f)&&!is_link($root.'/'.$f)){
    if(!copy($root.'/'.$f,$dir.'/'.$f))throw new RuntimeException('Copy failed');
    chmod($dir.'/'.$f,0600);$files[]=$f;
  }
  $hashes=[];foreach($files as $f)$hashes[$f]=hash_file('sha256',$dir.'/'.$f);
  if(file_put_contents($dir.'/manifest.json',json_encode(['created'=>gmdate('c'),'sha256'=>$hashes],JSON_PRETTY_PRINT|JSON_UNESCAPED_SLASHES),LOCK_EX)===false)throw new RuntimeException('Manifest failed');
  chmod($dir.'/manifest.json',0600);
  echo basename($dir)."\n";
}catch(Throwable $e){tk_log($e);fwrite(STDERR,"Backup incomplete: ".basename($dir)."; do not restore.\n");exit(1);}
