<?php
declare(strict_types=1);
if(PHP_SAPI!=='cli'){http_response_code(404);exit;}
require __DIR__.'/bootstrap.php';
// Verify a complete private backup and restore to a NEW directory only.
// The operator must separately perform an offline private-data migration.
try {
    $name=$argv[1]??'';$target=getenv('TK_RESTORE_DIR')?:'';
    if(!preg_match('/^[0-9]{8}-[0-9]{6}-[a-f0-9]{10}$/D',$name)||!str_starts_with($target,'/')||preg_match('~(?:^|/)\.\.(?:/|$)~',$target))throw new RuntimeException('Invalid backup or restore target');
    $root=tk_private();$source=tk_private_subdir('backups').'/'.$name;
    if(is_link($source)||!is_dir($source)||is_link($source.'/manifest.json'))throw new RuntimeException('Unsafe backup');
    $target=rtrim($target,'/');$parent=realpath(dirname($target));$document=realpath(dirname(__DIR__,2));
    if(!$parent||$target===''||file_exists($target)||is_link($target)||tk_inside($parent.'/'.basename($target),$root)||($document&&tk_inside($parent.'/'.basename($target),$document)))throw new RuntimeException('Restore requires a new private directory outside the live root');
    $manifest=json_decode((string)file_get_contents($source.'/manifest.json'),true,512,JSON_THROW_ON_ERROR);
    $files=$manifest['sha256']??null;if(!is_array($files)||!isset($files['tkgroup.sqlite']))throw new RuntimeException('Incomplete manifest');
    foreach($files as $file=>$hash){
      if(!is_string($file)||!preg_match('~^(?:tkgroup\.sqlite|\.secret|config\.php|uploads/[a-f0-9]{40}\.pdf|media/[a-f0-9]{40}\.(?:pdf|png|webp|jpg))$~D',$file)||!is_string($hash)||!preg_match('/^[a-f0-9]{64}$/D',$hash)||is_link($source.'/'.dirname($file))||is_link($source.'/'.$file)||!is_file($source.'/'.$file)||hash_file('sha256',$source.'/'.$file)!==$hash)throw new RuntimeException('Manifest verification failed');
    }
    $db=new SQLite3($source.'/tkgroup.sqlite',SQLITE3_OPEN_READONLY);
    if($db->querySingle('PRAGMA integrity_check')!=='ok')throw new RuntimeException('Database corrupt');
    $rs=$db->query('SELECT DISTINCT attachment FROM requests WHERE attachment IS NOT NULL');
    while($row=$rs->fetchArray(SQLITE3_ASSOC))if(!isset($files['uploads/'.$row['attachment']]))throw new RuntimeException('Missing request attachment');
    // Older backups may predate the CMS media table.
    if($db->querySingle("SELECT count(*) FROM sqlite_master WHERE type='table' AND name='media'")){
      $rs=$db->query('SELECT filename,sha256 FROM media');
      while($row=$rs->fetchArray(SQLITE3_ASSOC))if(($files['media/'.$row['filename']]??null)!==$row['sha256'])throw new RuntimeException('Missing CMS media');
    }
    $db->close();
    $stage=$parent.'/.tk-restore-'.bin2hex(random_bytes(12));
    if(!mkdir($stage,0700)||!mkdir($stage.'/uploads',0700)||!mkdir($stage.'/media',0700))throw new RuntimeException('Unable to stage restore');
    foreach($files as $file=>$hash){if(!copy($source.'/'.$file,$stage.'/'.$file)||hash_file('sha256',$stage.'/'.$file)!==$hash)throw new RuntimeException('Restore copy verification failed');chmod($stage.'/'.$file,0600);}
    if(file_exists($target)||!rename($stage,$target))throw new RuntimeException('Restore target changed');
    echo "Verified backup restored to a new private directory. Live data unchanged.\n";
}catch(Throwable $e){tk_log($e);fwrite(STDERR,"Restore failed. No live data changed; inspect the staged private directory if created.\n");exit(1);}
