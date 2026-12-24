<?php
declare(strict_types=1);
if(realpath($_SERVER['SCRIPT_FILENAME']??'')===__FILE__){http_response_code(404);exit;}

// The Python generator owns explicit, unique CMS slots. Only those tagged
// elements and the existing SEO metadata are rendered; all other HTML bytes
// remain untouched. Never parse/serialize an entire HTML5/SVG document.
function tk_cms_text(string $html,string $tag,string $field,string $value,bool $reveal=false): string {
    if($value==='')return $html;
    $marker=preg_quote($field,'~');
    $pattern='~(<'.$tag.'\b[^>]*\bdata-cms-field="'.$marker.'"[^>]*>)[^<]*(</'.$tag.'>)~';
    return preg_replace_callback($pattern,static function(array $m)use($value,$reveal):string{
        $open=$reveal?preg_replace('~\s+hidden(?=[\s>])~','',$m[1],1):$m[1];
        return ($open??$m[1]).tk_h($value).$m[2];
    },$html,1)??$html;
}
function tk_cms_attr(string $tag,string $attribute,string $value): string {
    $attribute=preg_quote($attribute,'~');
    return preg_replace_callback('~\s'.$attribute.'="[^"]*"~',static fn()=> ' '.$attribute.'="'.tk_h($value).'"',$tag,1)??$tag;
}
// One canonical patch plan, used by both raw HTML and the static-host fallback.
// Only tk_content() can supply published values; operation names and attributes
// are fixed. The fallback never interprets CMS text as HTML.
function tk_cms_plan(array $content): array {
    $out=[];
    foreach(['title','description','route_note','seo_title','seo_description'] as $field){
        $value=$content[$field]??'';
        if(is_string($value)&&$value!=='')$out[]=['slot'=>$field,'text'=>$value];
    }
    foreach($content as $field=>$value)if(is_string($value)&&$value!==''&&preg_match('/^spec_(?:[0-9]|1[0-3])$/D',$field))$out[]=['slot'=>$field,'text'=>$value];
    $photo=$content['photo']??'';$alt=$content['photo_alt']??'';
    $p=['slot'=>'photo'];
    if(is_string($photo)&&tk_media_id($photo)!==null)$p['src']=$photo;
    if(is_string($alt)&&trim($alt)!=='')$p['alt']=$alt;
    if(count($p)>1)$out[]=$p;
    $doc=$content['document']??'';$label=$content['document_label']??'';
    if(is_string($doc)&&tk_media_id($doc)!==null){
        $p=['slot'=>'document','href'=>$doc];if(is_string($label)&&trim($label)!=='')$p['text']=$label;$out[]=$p;
    }
    return $out;
}
function tk_cms_render(string $html,array $patches): string {
    if(!$patches)return $html; // Empty CMS is byte-identical to static page.
    $original=$html;
    foreach($patches as $patch){
        $field=$patch['slot'];$value=$patch['text']??'';
        if(in_array($field,['title','description','route_note'],true)||preg_match('/^spec_(?:[0-9]|1[0-3])$/D',$field)){
            $tag=$field==='title'?'h1':(str_starts_with($field,'spec_')?'span':'p');
            $html=tk_cms_text($html,$tag,$field,$value,$field==='route_note');continue;
        }
        if($field==='seo_title'){
            $safe=tk_h($value);
            $html=preg_replace_callback('~<title>[^<]*</title>~i',static fn()=>'<title>'.$safe.'</title>',$html,1)??$html;
            $html=preg_replace_callback('~<meta property="og:title" content="[^"]*">~i',static fn()=>'<meta property="og:title" content="'.$safe.'">',$html,1)??$html;continue;
        }
        if($field==='seo_description'){
            $safe=tk_h($value);
            $html=preg_replace_callback('~<meta name="description" content="[^"]*">~i',static fn()=>'<meta name="description" content="'.$safe.'">',$html,1)??$html;
            $html=preg_replace_callback('~<meta property="og:description" content="[^"]*">~i',static fn()=>'<meta property="og:description" content="'.$safe.'">',$html,1)??$html;continue;
        }
        if($field==='photo'){
            $html=preg_replace_callback('~<img\b(?=[^>]*\bdata-cms-field="photo")[^>]*>~',static function(array $m)use($patch):string{
                $tag=$m[0];$src=$patch['src']??'';$alt=$patch['alt']??'';
                if(is_string($src)&&tk_media_id($src)!==null){
                    $tag=tk_cms_attr($tag,'src',$src);
                    // The previous responsive srcset/sizes describe another image.
                    $tag=preg_replace('~\s+(?:srcset|sizes)="[^"]*"~','',$tag)??$tag;
                }
                if(is_string($alt)&&trim($alt)!=='')$tag=tk_cms_attr($tag,'alt',$alt);
                return $tag;
            },$html,1)??$html;continue;
        }
        if($field==='document'&&is_string($patch['href']??null)&&tk_media_id($patch['href'])!==null){
            $html=preg_replace_callback('~(<p\b[^>]*\bdata-cms-field="document"[^>]*>)(<a\b[^>]*>)([^<]*)(</a></p>)~',static function(array $m)use($patch):string{
                $p=preg_replace('~\s+hidden(?=[\s>])~','',$m[1],1)??$m[1];
                $a=tk_cms_attr($m[2],'href',$patch['href']);
                $label=$patch['text']??'';
                return $p.$a.(is_string($label)&&trim($label)!==''?tk_h($label):$m[3]).$m[4];
            },$html,1)??$html;
        }
    }
    // Mark only an actually changed server HTML document. Empty data must
    // remain byte-identical; the compatibility JS may query an empty plan.
    if($html!==$original)$html=preg_replace('~^<!doctype html><html(?=\s)~i','<!doctype html><html data-cms-rendered="1"',$html,1)??$html;
    return $html;
}
