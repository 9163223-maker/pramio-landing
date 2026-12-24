<?php
declare(strict_types=1);
require __DIR__.'/ops/bootstrap.php';
header('Cache-Control: no-store');header('X-Robots-Tag: noindex, nofollow');
ini_set('session.use_strict_mode','1');ini_set('session.use_only_cookies','1');
session_name('TKGROUPADMIN');session_set_cookie_params(['lifetime'=>0,'path'=>'/TK-Group/','secure'=>!empty($_SERVER['HTTPS'])&&$_SERVER['HTTPS']!=='off','httponly'=>true,'samesite'=>'Strict']);session_start();
if(empty($_SESSION['csrf']))$_SESSION['csrf']=bin2hex(random_bytes(32));
if(isset($_SESSION['last'])&&time()-$_SESSION['last']>3600){unset($_SESSION['uid']);session_regenerate_id(true);$_SESSION['csrf']=bin2hex(random_bytes(32));}
$_SESSION['last']=time();
$csrf=tk_h($_SESSION['csrf']);$error='';$note='';
function admin_h($x): string {return tk_h((string)$x);}
function admin_redirect(string $query=''): never {header('Location: admin.php'.$query, true,303);exit;}
function admin_form(string $action,string $csrf): string{return '<form method="post" class="form-grid"><input type="hidden" name="csrf" value="'.$csrf.'"><input type="hidden" name="action" value="'.admin_h($action).'">';}
function admin_field(string $name,string $label,string $type='text',string $value='',bool $req=true): string{return '<div class="field"><label for="'.admin_h($name).'">'.admin_h($label).'</label><input id="'.admin_h($name).'" name="'.admin_h($name).'" type="'.$type.'" value="'.admin_h($value).'" '.($req?'required':'').'></div>';}
function admin_opt(array $opts,string $selected=''): string {$s='';foreach($opts as $k=>$v){if(is_int($k))$k=$v;$s.='<option value="'.admin_h($k).'"'.($k===$selected?' selected':'').'>'.admin_h($v).'</option>';}return $s;}
function admin_select(string $name,string $label,array $opts,string $selected=''): string{return '<div class="field"><label for="'.admin_h($name).'">'.admin_h($label).'</label><select id="'.admin_h($name).'" name="'.admin_h($name).'">'.admin_opt($opts,$selected).'</select></div>';}
function admin_csvsafe($v): string {$v=(string)$v;return preg_match('/^[\s]*[=+\-@]/u',$v)?"'".$v:$v;}
$labels=['new'=>'Новая','processing'=>'В обработке','clarification'=>'Запрошены уточнения','proposal_prepared'=>'Подготовлено предложение','proposal_sent'=>'Предложение отправлено','negotiation'=>'Переговоры','contract'=>'Контракт','closed'=>'Закрыта'];
try{
$db=tk_db();$user=null;
if(isset($_SESSION['uid'])){$s=$db->prepare('SELECT id,username,role FROM users WHERE id=? AND active=1');$s->execute([(int)$_SESSION['uid']]);$user=$s->fetch()?:null;if(!$user)unset($_SESSION['uid']);}
if(($_SERVER['REQUEST_METHOD']??'GET')==='POST'){
    if(!tk_same_origin()||!hash_equals($_SESSION['csrf'],tk_post('csrf',100)))throw new InvalidArgumentException('Недействительный запрос. Обновите страницу.');
    $action=tk_post('action'); 
    if($action==='login'){
        if(!tk_rate($db,'admin:'.tk_ip(),8,900))throw new InvalidArgumentException('Слишком много попыток. Повторите позднее.');
        $s=$db->prepare('SELECT * FROM users WHERE username=? AND active=1');$s->execute([tk_post('username')]);$u=$s->fetch();
        if(!$u||!password_verify(tk_post('password',1024),$u['password_hash']))throw new InvalidArgumentException('Неверные учётные данные.');
        session_regenerate_id(true);$_SESSION['uid']=(int)$u['id'];$_SESSION['csrf']=bin2hex(random_bytes(32));admin_redirect();
    }
    if(!$user)throw new InvalidArgumentException('Требуется вход.');
    if($action==='logout'){$_SESSION=[];session_destroy();admin_redirect();}
    if($action==='status'){
        if(!in_array($user['role'],['admin','manager'],true))throw new InvalidArgumentException('Нет доступа.');
        $id=(int)tk_post('id');$new=tk_post('status');if(!in_array($new,TK_STATUSES,true))throw new InvalidArgumentException('Статус.');
        $comment=tk_post('comment',12000);$db->beginTransaction();
        $s=$db->prepare('SELECT status FROM requests WHERE id=?');$s->execute([$id]);$old=$s->fetchColumn();if($old===false)throw new InvalidArgumentException('Заявка не найдена.');
        $db->prepare('UPDATE requests SET status=? WHERE id=?')->execute([$new,$id]);$db->prepare('INSERT INTO activity(request_id,created,actor,action,comment) VALUES(?,?,?,?,?)')->execute([$id,gmdate('c'),$user['username'],$old.' → '.$new,$comment]);
        $db->commit();admin_redirect('?id='.$id);
    }
    if($action==='content'){
        if(!in_array($user['role'],['admin','editor'],true))throw new InvalidArgumentException('Нет доступа.');
        $l=tk_post('language');$p=tk_post('page');$field=tk_post('field');$value=tk_post('value',12000);
        $allowed=json_decode(file_get_contents(__DIR__.'/assets/catalog.json'),true);
        if(!in_array($l,TK_LANGS,true)||!in_array($p,$allowed['pages'],true)||!preg_match('/^(title|description|spec_[0-9]{1,2})$/D',$field))throw new InvalidArgumentException('Неверный ключ.');
        if($value==='')$db->prepare('DELETE FROM content WHERE language=? AND page=? AND field=?')->execute([$l,$p,$field]);
        else $db->prepare('INSERT INTO content(language,page,field,value,updated) VALUES(?,?,?,?,?) ON CONFLICT(language,page,field) DO UPDATE SET value=excluded.value,updated=excluded.updated')->execute([$l,$p,$field,$value,gmdate('c')]);
        admin_redirect('?view=content&saved=1');
    }
    if($action==='newuser'){
        if($user['role']!=='admin')throw new InvalidArgumentException('Нет доступа.');
        $u=tk_post('username');$p=tk_post('password',1024);$r=tk_post('role');
        if(!preg_match('/^[a-zA-Z0-9._-]{3,40}$/D',$u)||strlen($p)<14||!in_array($r,['admin','manager','editor'],true))throw new InvalidArgumentException('Нужен логин и пароль не менее 14 символов.');
        $db->prepare('INSERT INTO users(username,password_hash,role) VALUES(?,?,?)')->execute([$u,password_hash($p,PASSWORD_DEFAULT),$r]);admin_redirect('?view=users');
    }
    if($action==='disableuser'){
      if($user['role']!=='admin')throw new InvalidArgumentException('Нет доступа.');
      $id=(int)tk_post('user_id');if($id===(int)$user['id'])throw new InvalidArgumentException('Нельзя отключить свою учётную запись.');
      $db->prepare('UPDATE users SET active=0 WHERE id=?')->execute([$id]);admin_redirect('?view=users');
    }
}
if(isset($_GET['download'])||isset($_GET['export'])){if(!$user||!in_array($user['role'],['admin','manager'],true)){http_response_code(403);exit;}}
if($user&&in_array($user['role'],['admin','manager'],true)&&isset($_GET['download'])){
    $s=$db->prepare('SELECT attachment FROM requests WHERE id=?');$s->execute([(int)$_GET['download']]);$f=$s->fetchColumn();
    if(!is_string($f)||!preg_match('/^[a-f0-9]{40}\.pdf$/D',$f)||!is_file(tk_private().'/uploads/'.$f)){http_response_code(404);exit;}
    header('Content-Type: application/octet-stream');header('Content-Disposition: attachment; filename="specification.pdf"');header('Content-Length: '.filesize(tk_private().'/uploads/'.$f));readfile(tk_private().'/uploads/'.$f);exit;
}
if($user&&in_array($user['role'],['admin','manager'],true)&&isset($_GET['export'])){
    header('Content-Type: text/csv; charset=UTF-8');header('Content-Disposition: attachment; filename="TK-GROUP-requests.csv"');
    $o=fopen('php://output','w');fwrite($o,"\xEF\xBB\xBF");$keys=['name','company','country','email','phone','whatsapp','product','volume','requirements','packaging','transport','incoterms','destination','delivery_date','message','crop','price','vat','location','cleaning','rail'];
    fputcsv($o,array_merge(['reference','kind','created','language','status','source'],$keys),',','"','\\');
    foreach($db->query('SELECT * FROM requests ORDER BY id DESC') as $r){$p=json_decode($r['payload'],true);$row=[];foreach(['reference','kind','created','language','status','source'] as $k)$row[]=admin_csvsafe($r[$k]);foreach($keys as $k)$row[]=admin_csvsafe($p[$k]??'');fputcsv($o,$row,',','"','\\');}fclose($o);exit;
}
}catch(InvalidArgumentException $e){if(isset($db)&&$db->inTransaction())$db->rollBack();$error=$e->getMessage();}
catch(Throwable $e){if(isset($db)&&$db->inTransaction())$db->rollBack();tk_log($e);$error='Не удалось выполнить операцию. Проверьте настройки PHP и хранилища.';}
?><!doctype html><html lang="ru" dir="ltr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>TK GROUP — Администрирование</title><link rel="stylesheet" href="assets/style.css?v=R004"><style>.admin-nav{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:24px}.admin-table{width:100%;border-collapse:collapse;font-size:14px}.admin-table th,.admin-table td{text-align:left;border-bottom:1px solid #ccd6cc;padding:12px;vertical-align:top;overflow-wrap:anywhere}.scrolltable{overflow:auto}.admin-table a{text-decoration:underline}.admin-title{font-size:clamp(2rem,4vw,3rem);margin:0}.admin-logout{margin:0}.admin-logout button{padding:10px 15px}.metadata{display:grid;grid-template-columns:1fr 2fr;gap:8px}.metadata span{overflow-wrap:anywhere}@media(max-width:600px){.admin-title{font-size:1.85rem}.admin-nav{gap:8px}.metadata{grid-template-columns:1fr}.admin-table th,.admin-table td{padding:10px}.admin-nav .button{min-height:44px}}</style></head><body><div class="topbar"><div class="wrap">TK GROUP · Административная панель <a href="./">Публичный сайт</a></div></div><main class="section"><div class="wrap"><h1 class="admin-title">Экспортные заявки</h1><?php if($error):?><p class="error" role="alert"><?=admin_h($error)?></p><?php endif;?>
<?php if(empty($user)): ?><div class="box" style="max-width:520px;margin:25px auto"><h2>Вход</h2><?=admin_form('login',$csrf)?><?=admin_field('username','Логин')?><?=admin_field('password','Пароль','password')?><div class="full"><button type="submit" class="button">Войти</button></div></form><p class="small muted">Первичная учётная запись создаётся администратором сервера. Пароли по умолчанию отсутствуют.</p></div>
<?php else: ?><div class="admin-nav"><a class="button outline" href="admin.php">Заявки</a><?php if(in_array($user['role'],['admin','editor'],true)):?><a class="button outline" href="?view=content">Контент</a><?php endif;?><?php if($user['role']==='admin'):?><a class="button outline" href="?view=users">Пользователи</a><?php endif;?><?=admin_form('logout',$csrf)?><button class="button outline" type="submit">Выйти: <?=admin_h($user['username'])?></button></form></div>
<?php $view=$_GET['view']??'requests'; if($view==='content'&&in_array($user['role'],['admin','editor'],true)): $cat=json_decode(file_get_contents(__DIR__.'/assets/catalog.json'),true); ?>
<div class="box"><h2>Редактор текста и характеристик</h2><p class="muted">Пустое значение сбрасывает изменение. Для заголовка и описания используются ключи title и description; для характеристик товара — spec_0, spec_1 и далее в порядке отображения. Изменения отображаются публично при загрузке страницы. SEO требует пересборки.</p><?php if(isset($_GET['saved'])):?><p class="success">Изменение сохранено.</p><?php endif;?>
<?=admin_form('content',$csrf)?><?=admin_select('language','Язык',TK_LANGS)?><?=admin_select('page','Страница',array_combine($cat['pages'],array_map(fn($x)=>$x===''?'Главная':$x,$cat['pages'])))?><?=admin_select('field','Поле',array_merge(['title','description'],array_map(fn($i)=>'spec_'.$i,range(0,13))))?><div class="field full"><label for="value">Значение</label><textarea name="value" id="value" maxlength="3000"></textarea></div><button class="button" type="submit">Сохранить</button></form><div class="scrolltable"><table class="admin-table"><thead><tr><th>Язык</th><th>Страница</th><th>Поле</th><th>Значение</th></tr></thead><tbody><?php foreach($db->query('SELECT * FROM content ORDER BY updated DESC LIMIT 200') as $r):?><tr><td><?=admin_h($r['language'])?></td><td><?=admin_h($r['page'])?></td><td><?=admin_h($r['field'])?></td><td><?=admin_h($r['value'])?></td></tr><?php endforeach;?></tbody></table></div></div>
<?php elseif($view==='users'&&$user['role']==='admin'):?><div class="box"><h2>Пользователи и роли</h2><?=admin_form('newuser',$csrf)?><?=admin_field('username','Логин')?><?=admin_field('password','Новый пароль (от 14 символов)','password')?><?=admin_select('role','Роль',['admin','manager','editor'],'manager')?><button class="button" type="submit">Создать пользователя</button></form><div class="scrolltable"><table class="admin-table"><tr><th>Логин</th><th>Роль</th><th>Активность</th><th>Действие</th></tr><?php foreach($db->query('SELECT id,username,role,active FROM users ORDER BY id') as $u):?><tr><td><?=admin_h($u['username'])?></td><td><?=admin_h($u['role'])?></td><td><?=$u['active']?'Активен':'Отключён'?></td><td><?php if($u['active']&&(int)$u['id']!==(int)$user['id']):?><?=admin_form('disableuser',$csrf)?><input type="hidden" name="user_id" value="<?=(int)$u['id']?>"><button class="button outline" type="submit">Отключить</button></form><?php endif;?></td></tr><?php endforeach;?></table></div></div>
<?php elseif(in_array($user['role'],['admin','manager'],true)):?>
<?php if(isset($_GET['id'])): $s=$db->prepare('SELECT * FROM requests WHERE id=?');$s->execute([(int)$_GET['id']]);$r=$s->fetch();if($r):$payload=json_decode($r['payload'],true);?>
<div class="box"><a href="admin.php">← К списку</a><h2><?=admin_h($r['reference'])?></h2><div class="metadata"><?php foreach(['kind','language','created','status','source'] as $k):?><strong><?=admin_h($k)?></strong><span><?=admin_h($r[$k])?></span><?php endforeach;foreach($payload as $k=>$v):?><strong><?=admin_h($k)?></strong><span><?=admin_h($v)?></span><?php endforeach;?></div><?php if($r['attachment']):?><p><a class="button outline" href="?download=<?=(int)$r['id']?>">Скачать PDF</a></p><?php endif;?><h3>Изменить статус</h3><?=admin_form('status',$csrf)?><input type="hidden" name="id" value="<?=(int)$r['id']?>"><?=admin_select('status','Статус',$labels,$r['status'])?><div class="field full"><label for="comment">Внутренний комментарий</label><textarea id="comment" name="comment"></textarea></div><button type="submit" class="button">Сохранить</button></form><h3>История</h3><?php $s=$db->prepare('SELECT * FROM activity WHERE request_id=? ORDER BY id DESC');$s->execute([$r['id']]);foreach($s as $a):?><div class="specrow"><span><?=admin_h($a['created'])?> · <?=admin_h($a['actor'])?></span><span><?=admin_h($a['action'])?> <?=admin_h($a['comment']??'')?></span></div><?php endforeach;?></div><?php else:?><p>Заявка не найдена.</p><?php endif;?>
<?php else: $status=is_string($_GET['status']??null)?$_GET['status']:'';$kind=is_string($_GET['kind']??null)?$_GET['kind']:'';$q=is_string($_GET['q']??null)?substr($_GET['q'],0,160):'';$where=[];$args=[];if(in_array($status,TK_STATUSES,true)){$where[]='status=?';$args[]=$status;}if(in_array($kind,['buyer','supplier'],true)){$where[]='kind=?';$args[]=$kind;}if($q!==''){$where[]='(reference LIKE ? OR payload LIKE ?)';$args[]='%'.$q.'%';$args[]='%'.$q.'%';}$s=$db->prepare('SELECT * FROM requests'.($where?' WHERE '.implode(' AND ',$where):'').' ORDER BY id DESC LIMIT 300');$s->execute($args); ?>
<div class="box"><h2>Заявки покупателей и поставщиков</h2><form class="form-grid" method="get"><?=admin_field('q','Поиск','search',$q,false)?><?=admin_select('status','Статус',[''=>'Все']+$labels,$status)?><?=admin_select('kind','Тип',[''=>'Все','buyer'=>'Покупатель','supplier'=>'Поставщик'],$kind)?><button class="button" type="submit">Фильтровать</button></form><p><a class="button outline" href="?export=1">Экспорт CSV (Excel)</a></p><div class="scrolltable"><table class="admin-table"><thead><tr><th>Номер</th><th>Компания</th><th>Товар / т</th><th>Статус</th><th>Дата</th></tr></thead><tbody><?php foreach($s as $r):$p=json_decode($r['payload'],true);?><tr><td><a href="?id=<?=(int)$r['id']?>"><?=admin_h($r['reference'])?></a><br><?=admin_h($r['kind'])?> · <?=admin_h($r['language'])?></td><td><?=admin_h($p['company']??'')?><br><?=admin_h($p['country']??'')?></td><td><?=admin_h($p['product']??'')?> / <?=admin_h($p['volume']??'')?></td><td><?=admin_h($labels[$r['status']]??$r['status'])?></td><td><?=admin_h($r['created'])?></td></tr><?php endforeach;?></tbody></table></div></div>
<?php endif;else:?><p>Для этой роли доступен редактор контента.</p><?php endif;endif;?></div></main></body></html>
