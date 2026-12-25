<?php
declare(strict_types=1);
require __DIR__.'/ops/bootstrap.php';
tk_http_headers();header('Cache-Control: no-store');header('X-Robots-Tag: noindex, nofollow');
header("Content-Security-Policy: default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; object-src 'none'");
ini_set('session.use_strict_mode','1');ini_set('session.use_only_cookies','1');ini_set('session.use_trans_sid','0');
try{session_save_path(tk_private_subdir('sessions'));}catch(Throwable $e){tk_log($e);http_response_code(503);exit('Private session storage unavailable');}session_name('TKGROUPADMIN');session_set_cookie_params(['lifetime'=>0,'path'=>'/TK-Group/','secure'=>tk_https(),'httponly'=>true,'samesite'=>'Strict']);if(!session_start()){http_response_code(503);exit('Session unavailable');}
if(empty($_SESSION['csrf']))$_SESSION['csrf']=bin2hex(random_bytes(32));
if(isset($_SESSION['last'])&&time()-(int)$_SESSION['last']>3600){$_SESSION=[];session_regenerate_id(true);$_SESSION['csrf']=bin2hex(random_bytes(32));}
$_SESSION['last']=time();
$csrf=tk_h($_SESSION['csrf']);$error='';$user=null;$newFile=null;
function admin_h($x): string {return tk_h((string)$x);}
function admin_redirect(string $query=''): never {header('Location: admin.php'.$query,true,303);exit;}
function admin_form(string $action,string $csrf,bool $multipart=false): string{return '<form method="post" class="form-grid"'.($multipart?' enctype="multipart/form-data"':'').'><input type="hidden" name="csrf" value="'.$csrf.'"><input type="hidden" name="action" value="'.admin_h($action).'">';}
function admin_field(string $name,string $label,string $type='text',string $value='',bool $req=true): string{
    $autofill=$name==='password'?' autocomplete="current-password"':($name==='username'?' autocomplete="username"':'');
    return '<div class="field"><label for="'.admin_h($name).'">'.admin_h($label).'</label><input id="'.admin_h($name).'" name="'.admin_h($name).'" type="'.admin_h($type).'" value="'.admin_h($value).'"'.$autofill.($req?' required':'').'></div>';
}
function admin_opt(array $opts,string $selected=''): string {$s='';foreach($opts as $k=>$v){if(is_int($k))$k=$v;$s.='<option value="'.admin_h($k).'"'.((string)$k===$selected?' selected':'').'>'.admin_h($v).'</option>';}return $s;}
function admin_select(string $name,string $label,array $opts,string $selected=''): string{return '<div class="field"><label for="'.admin_h($name).'">'.admin_h($label).'</label><select id="'.admin_h($name).'" name="'.admin_h($name).'">'.admin_opt($opts,$selected).'</select></div>';}
function admin_csvsafe($v): string {$v=(string)$v;return preg_match('/^(?:[\\t\\r\\n]|[\\s\\x{FEFF}\\x{200B}-\\x{200F}]*[=+\\-@])/u',$v)?"'".$v:$v;}
function admin_get(string $key,int $max=240): string {$v=$_GET[$key]??'';return is_string($v)&&strlen($v)<=$max&&preg_match('//u',$v)?$v:'';}
function admin_filter(array $labels): array {
    $status=admin_get('status');$kind=admin_get('kind');$q=admin_get('q',160);$where=[];$args=[];
    if(in_array($status,TK_STATUSES,true)){$where[]='status=?';$args[]=$status;}else $status='';
    if(in_array($kind,['buyer','supplier'],true)){$where[]='kind=?';$args[]=$kind;}else $kind='';
    if($q!==''){$where[]='(reference LIKE ? ESCAPE \'!\' OR payload LIKE ? ESCAPE \'!\')';$needle='%'.strtr($q,['!'=>'!!','%'=>'!%','_'=>'!_']).'%';$args[]=$needle;$args[]=$needle;}
    return ['status'=>$status,'kind'=>$kind,'q'=>$q,'where'=>$where?' WHERE '.implode(' AND ',$where):'','args'=>$args];
}
function admin_deny(): never {http_response_code(403);throw new InvalidArgumentException('Нет доступа.');}
function admin_role(?array $user,array $allowed): void {if(!$user||!in_array($user['role'],$allowed,true))admin_deny();}
function admin_query(array $values): string{return '?'.http_build_query($values,'','&',PHP_QUERY_RFC3986);}
function admin_current_content(PDO $db,string $lang,string $page,string $field): string {
    $s=$db->prepare('SELECT value FROM content WHERE language=? AND page=? AND field=?');$s->execute([$lang,$page,$field]);$v=$s->fetchColumn();return is_string($v)?$v:'';
}
$fieldLabels=['kind'=>'Тип','language'=>'Язык','created'=>'Дата (UTC)','status'=>'Статус','source'=>'Источник','name'=>'Контактное лицо','company'=>'Компания','country'=>'Страна компании','market_context'=>'Целевой рынок (интерес)','email'=>'Email','phone'=>'Телефон','whatsapp'=>'WhatsApp','product'=>'Товар','volume'=>'Объём, т','requirements'=>'Требования','packaging'=>'Упаковка','transport'=>'Транспорт','incoterms'=>'Incoterms','destination'=>'Пункт назначения','delivery_date'=>'Дата поставки','message'=>'Сообщение','crop'=>'Урожай','price'=>'Цена','vat'=>'НДС','location'=>'Местоположение','cleaning'=>'Очистка','rail'=>'Железная дорога'];
$marketLabels=['india'=>'Индия','iran'=>'Иран','indonesia'=>'Индонезия','vietnam'=>'Вьетнам','uae'=>'ОАЭ','saudi-arabia'=>'Саудовская Аравия','sri-lanka'=>'Шри-Ланка','bangladesh'=>'Бангладеш','china'=>'Китай','uzbekistan'=>'Узбекистан','kazakhstan'=>'Казахстан','turkey'=>'Турция'];
$enumLabels=['buyer'=>'Покупатель','supplier'=>'Поставщик','yes'=>'Да','no'=>'Нет','bag25'=>'Мешки 25 кг','bag50'=>'Мешки 50 кг','fibc'=>'МКР/FIBC','pallet'=>'Палеты','bulk'=>'Навалом','bottle5'=>'5 л','custom'=>'Иная','container'=>'Контейнер','hopper'=>'Хоппер','wagon'=>'Крытый вагон','truck'=>'Автомобиль','ship'=>'Морская перевозка','bag'=>'Мешки'];
$labels=['new'=>'Новая','processing'=>'В обработке','clarification'=>'Запрошены уточнения','proposal_prepared'=>'Подготовлено предложение','proposal_sent'=>'Предложение отправлено','negotiation'=>'Переговоры','contract'=>'Контракт','closed'=>'Закрыта'];
$cmsLabels=['title'=>'Заголовок страницы (H1)','description'=>'Вводный текст','seo_title'=>'SEO title / Open Graph','seo_description'=>'SEO description / Open Graph','photo'=>'Фото товара','photo_alt'=>'Альтернативный текст фото','route_note'=>'Уточнение логистики / рынка','document'=>'Публичный PDF-документ','document_label'=>'Название публичного документа'];
for($i=0;$i<14;$i++)$cmsLabels['spec_'.$i]='Характеристика №'.($i+1);
try{
    $db=tk_db();
    if(isset($_SESSION['uid'])){$s=$db->prepare('SELECT id,username,role FROM users WHERE id=? AND active=1');$s->execute([(int)$_SESSION['uid']]);$user=$s->fetch()?:null;if(!$user||!in_array($user['role'],['admin','manager','editor'],true)){unset($_SESSION['uid']);$user=null;}}
    $method=$_SERVER['REQUEST_METHOD']??'GET';if(!in_array($method,['GET','POST','HEAD'],true)){header('Allow: GET, POST, HEAD');http_response_code(405);exit;}
    if($method==='POST'){
        if(!tk_same_origin()||!hash_equals($_SESSION['csrf'],tk_post('csrf',100))){http_response_code(403);throw new InvalidArgumentException('Недействительный запрос. Обновите страницу.');}
        $action=tk_post('action');
        if($action==='login'){
            if(!tk_rate($db,'admin:'.tk_ip(),8,900)){http_response_code(429);throw new InvalidArgumentException('Слишком много попыток. Повторите позднее.');}
            $name=tk_post('username',40);$password=tk_post('password',1024);
            $s=$db->prepare('SELECT * FROM users WHERE username=? AND active=1');$s->execute([$name]);$u=$s->fetch();
            // Verify one bcrypt hash even for unknown users; do not enumerate accounts.
            $valid=password_verify($password,$u['password_hash']??'$2y$10$C6UzMDM.H6dfI/f/IKxGhuGne0vO5Zac8n8ybEpT2QqQuOLYXlWbS');
            if(!$u||!$valid||!in_array($u['role'],['admin','manager','editor'],true)){http_response_code(401);throw new InvalidArgumentException('Неверные учётные данные.');}
            // Keep existing accounts compatible; enforce new password limits for newly created users.
            session_regenerate_id(true);$_SESSION=['uid'=>(int)$u['id'],'csrf'=>bin2hex(random_bytes(32)),'last'=>time()];admin_redirect();
        }
        if(!$user)admin_deny();
        if($action==='logout'){$_SESSION=[];$params=session_get_cookie_params();unset($params['lifetime']);setcookie(session_name(),'',array_merge($params,['expires'=>time()-3600]));session_destroy();admin_redirect();}
        if($action==='status'){
            admin_role($user,['admin','manager']);$id=(int)tk_post('id');$new=tk_post('status');if($id<=0||!in_array($new,TK_STATUSES,true))throw new InvalidArgumentException('Неверный статус или номер заявки.');
            $comment=tk_post('comment',12000);$db->beginTransaction();
            $s=$db->prepare('SELECT status FROM requests WHERE id=?');$s->execute([$id]);$old=$s->fetchColumn();if($old===false)throw new InvalidArgumentException('Заявка не найдена.');
            if($old!==$new||$comment!==''){$db->prepare('UPDATE requests SET status=? WHERE id=?')->execute([$new,$id]);$db->prepare('INSERT INTO activity(request_id,created,actor,action,comment) VALUES(?,?,?,?,?)')->execute([$id,gmdate('c'),$user['username'],$old===$new?'comment':$old.' / '.$new,$comment]);}
            $db->commit();admin_redirect('?id='.$id);
        }
        if($action==='content'){
            admin_role($user,['admin','editor']);$l=tk_post('language');$p=tk_post('page',120);$field=tk_post('field');$value=tk_post('value',12000);
            if(!tk_page($l,$p)||!tk_allowed_content_field($p,$field))throw new InvalidArgumentException('Поле недоступно для выбранной страницы.');
            $isMedia=in_array($field,TK_MEDIA_FIELDS,true);$hasUpload=isset($_FILES['asset'])&&($_FILES['asset']['error']??UPLOAD_ERR_NO_FILE)!==UPLOAD_ERR_NO_FILE;
            if($hasUpload&&!$isMedia)throw new InvalidArgumentException('Файл допустим только для полей фото или документа.');
            $db->beginTransaction();$old=admin_current_content($db,$l,$p,$field);$reset=tk_post('reset')==='1';
            if($reset){$value='';}elseif($isMedia){
                // Use only a validated upload or a media id registered by this app.
                if($hasUpload){
                    $mimes=$field==='photo'?['image/webp','image/jpeg','image/png']:['application/pdf'];
                    $meta=tk_validate_upload($_FILES['asset'],$field==='photo'?3*1024*1024:5*1024*1024,$mimes);
                    $ext=['image/webp'=>'webp','image/jpeg'=>'jpg','image/png'=>'png','application/pdf'=>'pdf'][$meta['mime']];$mid=bin2hex(random_bytes(20));$name=$mid.'.'.$ext;
                    $newFile=tk_private_subdir('media').'/'.$name;
                    if(!move_uploaded_file($_FILES['asset']['tmp_name'],$newFile))throw new RuntimeException('File save failed');chmod($newFile,0600);
                    $db->prepare('INSERT INTO media(id,filename,mime,bytes,sha256,created,actor,original_name) VALUES(?,?,?,?,?,?,?,?)')->execute([$mid,$name,$meta['mime'],$meta['size'],$meta['sha256'],gmdate('c'),$user['username'],$meta['name']]);
                    $value=tk_media_url($mid);
                }else{
                    $mid=tk_post('media_id',40);
                    if($mid==='')throw new InvalidArgumentException('Выберите ранее загруженный файл или загрузите новый. Для удаления нажмите «Сбросить».');
                    if(!preg_match('/^[a-f0-9]{40}$/D',$mid))throw new InvalidArgumentException('Недействительный файл.');
                    $s=$db->prepare('SELECT mime FROM media WHERE id=?');$s->execute([$mid]);$mime=$s->fetchColumn();
                    if(!is_string($mime)||($field==='photo'?!str_starts_with($mime,'image/'):$mime!=='application/pdf'))throw new InvalidArgumentException('Неверный тип файла.');$value=tk_media_url($mid);
                }
            }else{
                $max=match($field){'title'=>480,'seo_title'=>320,'seo_description'=>960,'photo_alt'=>640,'document_label'=>360,default=>12000};
                if(strlen($value)>$max)throw new InvalidArgumentException('Слишком длинный текст.');
            }
            if($old!==$value){
                if($value==='')$db->prepare('DELETE FROM content WHERE language=? AND page=? AND field=?')->execute([$l,$p,$field]);
                else $db->prepare('INSERT INTO content(language,page,field,value,updated) VALUES(?,?,?,?,?) ON CONFLICT(language,page,field) DO UPDATE SET value=excluded.value,updated=excluded.updated')->execute([$l,$p,$field,$value,gmdate('c')]);
                $db->prepare('INSERT INTO content_history(language,page,field,action,created,actor) VALUES(?,?,?,?,?,?)')->execute([$l,$p,$field,$value===''?'reset':'publish',gmdate('c'),$user['username']]);
            }
            $db->commit();$newFile=null;admin_redirect(admin_query(['view'=>'content','language'=>$l,'page'=>$p,'field'=>$field,'saved'=>1]));
        }
        if($action==='newuser'){
            admin_role($user,['admin']);$u=tk_post('username',40);$p=tk_post('password',1024);$r=tk_post('role');
            if(!preg_match('/^[a-zA-Z0-9._-]{3,40}$/D',$u)||strlen($p)<14||strlen($p)>72||!in_array($r,['admin','manager','editor'],true))throw new InvalidArgumentException('Нужен логин и пароль длиной от 14 до 72 байт.');
            $db->prepare('INSERT INTO users(username,password_hash,role) VALUES(?,?,?)')->execute([$u,password_hash($p,PASSWORD_DEFAULT),$r]);admin_redirect('?view=users');
        }
        if($action==='disableuser'){
            admin_role($user,['admin']);$id=(int)tk_post('user_id');if($id===(int)$user['id']||$id<=0)throw new InvalidArgumentException('Нельзя отключить свою учётную запись.');
            $db->prepare('UPDATE users SET active=0 WHERE id=?')->execute([$id]);admin_redirect('?view=users');
        }
        http_response_code(400);throw new InvalidArgumentException('Неизвестное действие.');
    }
    if(isset($_GET['download'])||isset($_GET['export'])){if(!$user||!in_array($user['role'],['admin','manager'],true)){http_response_code(403);exit;}}
    if(isset($_GET['download'])){
        $id=admin_get('download');if(!ctype_digit($id)||$id==='0'){http_response_code(404);exit;}
        $s=$db->prepare('SELECT attachment FROM requests WHERE id=?');$s->execute([(int)$id]);$f=$s->fetchColumn();
        if(!is_string($f)||!preg_match('/^[a-f0-9]{40}\\.pdf$/D',$f)){http_response_code(404);exit;}
        $path=tk_private_subdir('uploads').'/'.$f;if(is_link($path)||!is_file($path)){http_response_code(404);exit;}
        header('Content-Type: application/octet-stream');header('Content-Disposition: attachment; filename="specification.pdf"');header('Content-Length: '.filesize($path));if($method!=='HEAD')readfile($path);exit;
    }
    if(isset($_GET['export'])){
        header('Content-Type: text/csv; charset=UTF-8');header('Content-Disposition: attachment; filename="TK-GROUP-requests.csv"');
        if($method==='HEAD')exit;
        $o=fopen('php://output','w');fwrite($o,"\xEF\xBB\xBF");$keys=['name','company','country','email','phone','whatsapp','product','volume','requirements','packaging','transport','incoterms','destination','delivery_date','message','crop','price','vat','location','cleaning','rail','market_context'];$baseKeys=['reference','kind','created','language','status','source'];
        fputcsv($o,array_merge($baseKeys,$keys),',','"','');$f=admin_filter($labels);$s=$db->prepare('SELECT * FROM requests'.$f['where'].' ORDER BY id DESC');$s->execute($f['args']);
        foreach($s as $r){$p=json_decode($r['payload'],true);$row=[];foreach($baseKeys as $k)$row[]=admin_csvsafe($r[$k]);foreach($keys as $k)$row[]=admin_csvsafe($p[$k]??'');fputcsv($o,$row,',','"','');}fclose($o);exit;
    }
}catch(InvalidArgumentException $e){if(isset($db)&&$db->inTransaction())$db->rollBack();if($newFile&&is_file($newFile))@unlink($newFile);if((http_response_code()?:200)===200)http_response_code(422);$error=$e->getMessage();}
catch(Throwable $e){if(isset($db)&&$db->inTransaction())$db->rollBack();if($newFile&&is_file($newFile))@unlink($newFile);tk_log($e);http_response_code(503);$error='Не удалось выполнить операцию. Проверьте настройки PHP и хранилища.';}
$view=admin_get('view');if($view==='')$view=$user&&$user['role']==='editor'?'content':'requests';
?><!doctype html><html lang="ru" dir="ltr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>TK GROUP | Администрирование</title><link rel="icon" href="assets/favicon.svg"><link rel="stylesheet" href="assets/style.css?v=__TK_RELEASE__"><style>
.admin-header{padding:14px 0;border-bottom:1px solid #cbd4ce;background:#fff}.admin-header .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}.admin-brand{display:flex;align-items:center;gap:16px}.admin-brand img{display:block;width:168px;max-width:100%;height:auto}.admin-release{font-size:.8rem;color:#42554a}.admin-nav{display:flex;flex-wrap:wrap;gap:10px;margin:24px 0}.admin-table{width:100%;border-collapse:collapse;font-size:.9rem}.admin-table th,.admin-table td{text-align:left;border-bottom:1px solid #cbd4ce;padding:12px;vertical-align:top;overflow-wrap:anywhere}.scrolltable{max-width:100%;overflow:auto}.admin-table a{text-decoration:underline}.admin-title{font-size:clamp(1.8rem,4vw,3rem);margin:0}.admin-login{max-width:520px;margin:25px auto}.admin-logout{margin:0}.metadata{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2fr);gap:8px}.metadata span{overflow-wrap:anywhere}.admin-actions{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:16px 0}.admin-actions .button,.admin-nav .button{min-height:44px}.admin-preview{max-width:300px;height:auto}.admin-note{padding:10px 0}.admin-status{display:block}.admin-nav form{margin:0}.admin-table form{display:block}.admin-table .button{min-height:44px}.admin-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:16px}.admin-grid .full{grid-column:1/-1}.admin-grid .field{min-width:0}.admin-grid textarea{width:100%;max-width:100%}.admin-back{display:inline-flex;align-items:center;min-height:44px}.admin-actions form{margin:0}.admin-empty{padding:20px 0}.admin-table td:first-child{min-width:100px}.admin-table th{font-weight:650}.admin-page-title{font-size:1.5rem;margin:16px 0}.admin-note small{display:block}.admin-media-field{margin:16px 0}.admin-media-field input[type=file]{max-width:100%}@media(max-width:600px){.admin-header .wrap{gap:8px}.admin-brand{gap:8px}.admin-brand img{width:140px}.admin-title{font-size:1.7rem}.admin-nav{gap:8px}.metadata{grid-template-columns:1fr}.admin-table th,.admin-table td{padding:8px}.admin-table{font-size:.84rem}}
</style></head><body><header class="admin-header"><div class="wrap"><a class="admin-brand" href="admin.php"><img src="assets/brand-light.svg" alt="TK GROUP, EXPORT"><span>Администрирование</span></a><div><a href="./">Публичный сайт</a> <span class="admin-release" aria-label="Версия">__TK_RELEASE__</span></div></div></header><main class="section"><div class="wrap"><h1 class="admin-title">Панель управления</h1><?php if($error):?><p class="error" role="alert"><?=admin_h($error)?></p><?php endif;?>
<?php if(empty($user)):?>
<div class="box admin-login"><h2>Вход</h2><?=admin_form('login',$csrf)?><?=admin_field('username','Логин')?><?=admin_field('password','Пароль','password')?><div class="full"><button type="submit" class="button">Войти</button></div></form><p class="small muted">Первичная учётная запись создаётся администратором сервера. Пароли по умолчанию отсутствуют.</p></div>
<?php else:?>
<nav class="admin-nav" aria-label="Разделы управления"><?php if(in_array($user['role'],['admin','manager'],true)):?><a class="button outline" href="admin.php" <?=$view==='requests'?'aria-current="page"':''?>>Заявки</a><?php endif;?><?php if(in_array($user['role'],['admin','editor'],true)):?><a class="button outline" href="?view=content" <?=$view==='content'?'aria-current="page"':''?>>Контент</a><?php endif;?><?php if($user['role']==='admin'):?><a class="button outline" href="?view=users" <?=$view==='users'?'aria-current="page"':''?>>Пользователи</a><?php endif;?><?=admin_form('logout',$csrf)?><button class="button outline" type="submit">Выйти: <?=admin_h($user['username'])?></button></form></nav>
<?php if($view==='content'&&in_array($user['role'],['admin','editor'],true)):
    $cat=tk_catalog();$lang=admin_get('language');if(!in_array($lang,TK_LANGS,true))$lang='en';$page=admin_get('page',120);if(!tk_page($lang,$page))$page='';
    $field=admin_get('field');$opts=array_filter($cmsLabels,fn($f)=>tk_allowed_content_field($page,$f),ARRAY_FILTER_USE_KEY);if(!isset($opts[$field]))$field='title';
    $isMedia=in_array($field,TK_MEDIA_FIELDS,true);$current=admin_current_content($db,$lang,$page,$field);$mediaOpts=[''=>'Новый файл'];
    if($isMedia){$mimeFilter=$field==='photo'?"mime LIKE 'image/%'":"mime='application/pdf'";foreach($db->query('SELECT id,original_name,created FROM media WHERE '.$mimeFilter.' ORDER BY created DESC') as $item)$mediaOpts[$item['id']]=$item['original_name'].' / '.$item['created'];}
    $publicPage='/TK-Group/'.$lang.'/'.($page===''?'':$page.'/'); ?>
<div class="box"><h2>Редактор страниц</h2><p class="muted">Выберите язык, страницу и поле, затем откройте текущее значение. Правка сохраняется для выбранного языка. Структура 420 страниц и 17 товаров остаётся фиксированной; неподтверждённые новые маршруты не добавляются.</p>
<?php if(isset($_GET['saved'])):?><p class="success" role="status">Изменение сохранено.</p><?php endif;?>
<form method="get" class="form-grid"><input type="hidden" name="view" value="content"><?=admin_select('language','Язык',TK_LANGS,$lang)?><?=admin_select('page','Страница',array_combine($cat['pages'],array_map(fn($x)=>$x===''?'Главная':$x,$cat['pages'])),$page)?><?=admin_select('field','Поле',$cmsLabels,$field)?><button class="button" type="submit">Открыть поле</button></form>
<div class="admin-actions"><a class="button outline" href="<?=admin_h($publicPage)?>" target="_blank" rel="noopener">Открыть публичную страницу</a></div>
<h3><?=admin_h($opts[$field])?></h3><p class="small muted"><?=admin_h($lang.' / '.($page?:'Главная'))?></p>
<?=admin_form('content',$csrf,true)?><input type="hidden" name="language" value="<?=admin_h($lang)?>"><input type="hidden" name="page" value="<?=admin_h($page)?>"><input type="hidden" name="field" value="<?=admin_h($field)?>">
<?php if($isMedia):?>
<div class="field full admin-media-field"><label for="asset">Загрузить <?=($field==='photo'?'фото (JPEG, PNG, WebP до 3 МБ)':'PDF (до 5 МБ)')?></label><input id="asset" name="asset" type="file" accept="<?=($field==='photo'?'image/jpeg,image/png,image/webp':'application/pdf')?>"></div>
<?=admin_select('media_id','Или выбрать ранее загруженный файл',$mediaOpts,tk_media_id($current)??'')?>
<?php if(tk_media_id($current)!==null):?><div class="full"><?php if($field==='photo'):?><img class="admin-preview" src="<?=admin_h($current)?>" alt="Текущее фото"><?php else:?><a class="button outline" href="<?=admin_h($current)?>">Текущий PDF</a><?php endif;?></div><?php endif;?>
<p class="small muted full">Загрузка и сохранение делают этот файл общедоступным. Не загружайте приватные документы, реквизиты, файлы с персональными данными или чужие фотографии без разрешения. PDF заявок хранятся отдельно.</p>
<?php else:?><div class="field full"><label for="value">Новое значение</label><textarea id="value" name="value" maxlength="3000" rows="5"><?=admin_h($current)?></textarea><small>Пустое значение восстанавливает исходный текст.</small></div><?php endif;?>
<?php if(str_starts_with($field,'seo_')):?><p class="small full muted">Метаданные применяются серверным HTML-рендерером на Apache с mod_rewrite. Проверка фактического ответа после размещения обязательна.</p><?php endif;?>
<div class="full admin-actions"><button class="button" type="submit">Сохранить и опубликовать</button><button class="button outline" type="submit" name="reset" value="1">Сбросить</button></div></form>
<h3>Опубликованные изменения</h3><div class="scrolltable"><table class="admin-table"><thead><tr><th>Язык</th><th>Страница</th><th>Поле</th><th>Значение</th><th>Дата (UTC)</th></tr></thead><tbody><?php foreach($db->query('SELECT * FROM content ORDER BY updated DESC LIMIT 200') as $r):?><tr><td><?=admin_h($r['language'])?></td><td><?=admin_h($r['page']?:'Главная')?></td><td><a href="<?=admin_h(admin_query(['view'=>'content','language'=>$r['language'],'page'=>$r['page'],'field'=>$r['field']]))?>"><?=admin_h($cmsLabels[$r['field']]??$r['field'])?></a></td><td><?=admin_h($r['value'])?></td><td><?=admin_h($r['updated'])?></td></tr><?php endforeach;?></tbody></table></div>
<h3>Журнал изменений контента</h3><div class="scrolltable"><table class="admin-table"><thead><tr><th>Дата (UTC)</th><th>Пользователь</th><th>Язык / страница</th><th>Поле</th><th>Действие</th></tr></thead><tbody><?php foreach($db->query('SELECT * FROM content_history ORDER BY id DESC LIMIT 150') as $r):?><tr><td><?=admin_h($r['created'])?></td><td><?=admin_h($r['actor'])?></td><td><?=admin_h($r['language'].' / '.($r['page']?:'Главная'))?></td><td><?=admin_h($cmsLabels[$r['field']]??$r['field'])?></td><td><?=$r['action']==='publish'?'Опубликовано':'Сброшено'?></td></tr><?php endforeach;?></tbody></table></div></div>
<?php elseif($view==='users'&&$user['role']==='admin'):?>
<div class="box"><h2>Пользователи и роли</h2><?=admin_form('newuser',$csrf)?><?=admin_field('username','Логин')?><?=admin_field('password','Новый пароль (от 14 символов)','password')?><?=admin_select('role','Роль',['admin','manager','editor'],'manager')?><button class="button" type="submit">Создать пользователя</button></form><div class="scrolltable"><table class="admin-table"><thead><tr><th>Логин</th><th>Роль</th><th>Активность</th><th>Действие</th></tr></thead><tbody><?php foreach($db->query('SELECT id,username,role,active FROM users ORDER BY id') as $u):?><tr><td><?=admin_h($u['username'])?></td><td><?=admin_h($u['role'])?></td><td><?=$u['active']?'Активен':'Отключён'?></td><td><?php if($u['active']&&(int)$u['id']!==(int)$user['id']):?><?=admin_form('disableuser',$csrf)?><input type="hidden" name="user_id" value="<?=(int)$u['id']?>"><button class="button outline" type="submit">Отключить</button></form><?php endif;?></td></tr><?php endforeach;?></tbody></table></div></div>
<?php elseif($view==='requests'&&in_array($user['role'],['admin','manager'],true)):?>
<?php if(isset($_GET['id'])):$id=admin_get('id');$s=$db->prepare('SELECT * FROM requests WHERE id=?');$s->execute([ctype_digit($id)?(int)$id:0]);$r=$s->fetch();if($r):$payload=json_decode($r['payload'],true);?>
<div class="box"><a class="admin-back" href="admin.php">К списку заявок</a><h2><?=admin_h($r['reference'])?></h2><div class="metadata"><?php foreach(['kind','language','created','status','source'] as $k):?><strong><?=admin_h($fieldLabels[$k]??$k)?></strong><span><?=admin_h(($k==='status'?$labels[$r[$k]]??$r[$k]:($enumLabels[$r[$k]]??$r[$k])))?></span><?php endforeach;foreach($payload as $k=>$v):?><strong><?=admin_h($fieldLabels[$k]??$k)?></strong><span><?=admin_h($k==='market_context'?($marketLabels[$v]??$v):(in_array($k,['packaging','transport','vat','cleaning','rail'],true)?($enumLabels[$v]??$v):$v))?></span><?php endforeach;?></div><?php if($r['attachment']):?><p><a class="button outline" href="?download=<?=(int)$r['id']?>">Скачать PDF</a></p><?php endif;?><h3>Изменить статус</h3><?=admin_form('status',$csrf)?><input type="hidden" name="id" value="<?=(int)$r['id']?>"><?=admin_select('status','Статус',$labels,$r['status'])?><div class="field full"><label for="comment">Внутренний комментарий</label><textarea id="comment" name="comment" maxlength="3000"></textarea></div><button type="submit" class="button">Сохранить</button></form><h3>История</h3><?php $s=$db->prepare('SELECT * FROM activity WHERE request_id=? ORDER BY id DESC');$s->execute([$r['id']]);foreach($s as $a):?><div class="specrow"><span><?=admin_h($a['created'])?> / <?=admin_h($a['actor'])?></span><span><?=admin_h(str_replace(" ".hex2bin("e28692")." "," / ",['created'=>'Создана','comment'=>'Комментарий'][$a['action']]??$a['action']))?> <?=admin_h($a['comment']??'')?></span></div><?php endforeach;?>
<h3>Уведомления</h3><?php $s=$db->prepare('SELECT kind,state,created FROM outbox WHERE request_id=? ORDER BY id');$s->execute([$r['id']]);$notices=$s->fetchAll();if(!$notices):?><p class="muted">Почтовых задач нет.</p><?php else:foreach($notices as $n):?><div class="specrow"><span><?=admin_h($n['kind']==='manager'?'Менеджер':'Заявитель')?></span><span><?=admin_h(['pending'=>'Ожидает отправки','sending'=>'В работе','sent'=>'Принято почтовым сервером','failed'=>'Ошибка отправки'][$n['state']]??$n['state'])?> / <?=admin_h($n['created'])?></span></div><?php endforeach;endif;?><p class="small muted">Статус почтовой передачи не подтверждает фактическое получение сообщения.</p></div><?php else:?><p>Заявка не найдена.</p><?php endif;?>
<?php else:$f=admin_filter($labels);$status=$f['status'];$kind=$f['kind'];$q=$f['q'];$s=$db->prepare('SELECT COUNT(*) FROM requests'.$f['where']);$s->execute($f['args']);$total=(int)$s->fetchColumn();$pages=max(1,(int)ceil($total/50));$pn=admin_get('pn');$pn=min($pages,max(1,ctype_digit($pn)?(int)$pn:1));$offset=($pn-1)*50;$s=$db->prepare('SELECT * FROM requests'.$f['where'].' ORDER BY id DESC LIMIT 50 OFFSET '.(int)$offset);$s->execute($f['args']);$query=['status'=>$status,'kind'=>$kind,'q'=>$q];?>
<div class="box"><h2>Заявки покупателей и поставщиков</h2><form class="form-grid" method="get"><?=admin_field('q','Поиск','search',$q,false)?><?=admin_select('status','Статус',[''=>'Все']+$labels,$status)?><?=admin_select('kind','Тип',[''=>'Все','buyer'=>'Покупатель','supplier'=>'Поставщик'],$kind)?><button class="button" type="submit">Фильтровать</button></form><div class="admin-actions"><a class="button outline" href="<?=admin_h(admin_query(['export'=>1]+$query))?>">Экспорт выборки CSV (Excel)</a><span>Найдено: <?=$total?></span></div><?php if($total===0):?><p class="admin-empty muted">Заявки не найдены.</p><?php else:?><div class="scrolltable"><table class="admin-table"><thead><tr><th>Номер</th><th>Компания</th><th>Товар / т</th><th>Статус</th><th>Дата (UTC)</th></tr></thead><tbody><?php foreach($s as $r):$p=json_decode($r['payload'],true);?><tr><td><a href="?id=<?=(int)$r['id']?>"><?=admin_h($r['reference'])?></a><br><?=admin_h($enumLabels[$r['kind']]??$r['kind'])?> / <?=admin_h($r['language'])?></td><td><?=admin_h($p['company']??'')?><br><?=admin_h($p['country']??'')?></td><td><?=admin_h($p['product']??'')?> / <?=admin_h($p['volume']??'')?></td><td><?=admin_h($labels[$r['status']]??$r['status'])?></td><td><?=admin_h($r['created'])?></td></tr><?php endforeach;?></tbody></table></div><nav class="admin-actions" aria-label="Страницы заявок"><?php if($pn>1):?><a class="button outline" href="<?=admin_h(admin_query($query+['pn'=>$pn-1]))?>">Предыдущая</a><?php endif;?><span>Страница <?=$pn?> из <?=$pages?></span><?php if($pn<$pages):?><a class="button outline" href="<?=admin_h(admin_query($query+['pn'=>$pn+1]))?>">Следующая</a><?php endif;?></nav><?php endif;?></div>
<?php endif;else:?> <p>Выбранный раздел недоступен для этой роли.</p><?php endif;endif;?></div></main></body></html>
