#!/usr/bin/env python3
"""Join PBW mesh-uniform inputs to PBX defaults and the decoded effect GLSL."""
from __future__ import annotations
import argparse, hashlib, json, re, struct
from pathlib import Path
import decode_panel_material_chain as chain


def sha(b): return hashlib.sha256(b).hexdigest()
def ascii_names(b): return [x.decode('ascii') for x in re.findall(rb'[A-Za-z_][A-Za-z0-9_./-]{2,}', b or b'')]


def pbx_meshes(root):
    data=(root/'scene.pbx').read_bytes(); top=list(chain.pbfields(data)); root_node=chain.first(top,1)
    resource_table=chain.first(top,3); materials={}
    for n,w,raw in chain.pbfields(resource_table):
        if n==1 and w==2:
            fs=list(chain.pbfields(raw));name=chain.as_text(chain.first(fs,1));effect=chain.as_text(chain.first(fs,3))
            if name:materials[name]=effect
    meshes=[]
    def walk(node):
        for n,w,raw in chain.pbfields(node):
            if n==11 and w==2:
                af=list(chain.pbfields(raw)); mm=chain.first(af,1); mp=chain.first(list(chain.pbfields(mm)),1) if mm else None
                path=mp.decode(errors='replace') if mp else None; mat=chain.as_text(chain.first(af,3))
                defaults=[]
                for fn,fw,u in af:
                    if fn==4 and fw==2:
                        uf=list(chain.pbfields(u));un=chain.first(uf,1)
                        if un:defaults.append(un.decode(errors='replace'))
                if path:meshes.append({'path':path,'mesh':path.rsplit('|',1)[-1],'material':mat,'effect':materials.get(mat),'pbx_defaults':sorted(set(defaults))})
            if n==10 and w==2:walk(raw)
    walk(root_node)
    return meshes,sha(data)



def floats_in(raw, depth=0):
    if depth>10:return []
    values=[]
    try:
        for n,w,v in chain.pbfields(raw):
            if w==5:values.append(struct.unpack('<f',v)[0])
            elif w==2:values.extend(floats_in(v,depth+1))
    except Exception:pass
    return values



def pbw_custom_parameters(root):
    data=(root/'widget.pbw').read_bytes();body=chain.first(list(chain.pbfields(data)),1);items=[]
    for n,w,raw in chain.pbfields(body):
        if n!=19 or w!=2:continue
        fs=list(chain.pbfields(raw));name_terms=ascii_names(chain.first(fs,1));name=name_terms[-1] if name_terms else None
        expression_raw=chain.first(fs,2);curve_raw=chain.first(fs,3)
        expression=parse_graph_input(expression_raw) if expression_raw else None
        curve_type=None;points=[]
        if curve_raw:
            cf=list(chain.pbfields(curve_raw));curve_type=next((v for a,b,v in cf if a==1 and b==0),None)
            for a,b,point in cf:
                if a==2 and b==2:
                    pf=list(chain.pbfields(point));components={}
                    for fn,fw,component in pf:
                        if fw==2:components[f'field{fn}_float32s']=floats_in(component)
                    points.append(components)
        items.append({'name':name,'expression':expression,'curve_type_code':curve_type,'curve_points':points})
    return items

def pbw_parameters(root):
    data=(root/'widget.pbw').read_bytes();body=chain.first(list(chain.pbfields(data)),1);params=[]
    for n,w,raw in chain.pbfields(body):
        if n!=4 or w!=2:continue
        fs=list(chain.pbfields(raw));name_terms=ascii_names(chain.first(fs,1));name=name_terms[-1] if name_terms else None
        if not name:continue
        value_raw=chain.first(fs,2);alias_raw=chain.first(fs,3)
        float_values=floats_in(value_raw) if value_raw else []
        string_values=ascii_names(value_raw) if value_raw else []
        int_values=[]
        def collect_ints(blob,depth=0):
            if depth>8:return
            try:
                for fn,fw,v in chain.pbfields(blob):
                    if fw==0:int_values.append((fn,v))
                    elif fw==2:collect_ints(v,depth+1)
            except Exception:pass
        if value_raw:collect_ints(value_raw)
        if float_values:kind,default='float32',float_values[-1]
        elif string_values:kind,default='string',string_values[-1]
        elif int_values:kind,default='integer',int_values[-1][1]
        else:kind,default=None,None
        alias_terms=ascii_names(alias_raw) if alias_raw else []
        alias=alias_terms[-1] if alias_terms else None
        type_values=[]
        def collect_type(blob,depth=0):
            if depth>6:return
            try:
                for fn,fw,v in chain.pbfields(blob):
                    if fw==0:type_values.append((fn,v))
                    elif fw==2:collect_type(v,depth+1)
            except Exception:pass
        if alias_raw:collect_type(alias_raw)
        params.append({'name':name,'default_type':kind,'default_value':default,'alias':alias,
                       'raw_type_code':type_values[-1][1] if type_values else None})
    return params

def pbw_meshes(root, allowed_paths):
    data=(root/'widget.pbw').read_bytes(); top=list(chain.pbfields(data)); body=chain.first(top,1); result={}
    for n,w,obj in chain.pbfields(body):
        if n!=7 or w!=2:continue
        fs=list(chain.pbfields(obj)); idraw=chain.first(fs,1)
        m=re.search(rb'.(\|[A-Za-z0-9_./|-]+)',idraw or b'')
        if not m:continue
        path=m.group(1).decode()
        if path not in allowed_paths:continue
        bindings=[]
        for fn,fw,b in fs:
            if fn!=4 or fw!=2:continue
            bf=list(chain.pbfields(b)); inp=chain.first(bf,1);src=chain.first(bf,2)
            names=ascii_names(inp);sources=ascii_names(src)
            if names:
                bindings.append({'uniform':names[-1],'source_terms':sources})
        if path in result:raise ValueError(f'duplicate PBW mesh object {path}')
        result[path]=bindings
    return result,sha(data)


def name_from_wrapper(raw):
    names=ascii_names(raw or b'')
    return names[-1] if names else None


def floats_in(raw, depth=0):
    if depth>10:return []
    values=[]
    try:
        for n,w,v in chain.pbfields(raw):
            if w==5:values.append(struct.unpack('<f',v)[0])
            elif w==2:values.extend(floats_in(v,depth+1))
    except Exception:pass
    return values


def parse_graph_input(raw, depth=0):
    fields=list(chain.pbfields(raw));result={'raw_hex':raw.hex()}
    direct=next((v for n,w,v in fields if n==1 and w==2),None)
    if direct:result['direct_reference']=name_from_wrapper(direct)
    second=next((v for n,w,v in fields if n==2 and w==2),None)
    if second:
        sf=list(chain.pbfields(second))
        flag=next((v for n,w,v in sf if n==4 and w==0),None)
        if flag is not None:result['raw_reference_flag']=flag
        ref12=next((v for n,w,v in sf if n==12 and w==2),None)
        if ref12:result['nested_reference']=name_from_wrapper(ref12)
        nested=next((v for n,w,v in sf if n==5 and w==2),None)
        if nested:result['nested_node']=parse_graph_node(nested,depth+1)
        inner=next((v for n,w,v in sf if n==1 and w==2),None)
        if inner:
            values=floats_in(inner)
            if values:result['constant_float32_values']=values
    return result


def parse_graph_node(raw, depth=0):
    if depth>12:return {'truncated':True}
    fields=list(chain.pbfields(raw))
    code=next((v for n,w,v in fields if n==1 and w==0),None)
    settings=[v for n,w,v in fields if n==2 and w==0]
    inputs=[parse_graph_input(v,depth+1) for n,w,v in fields if n==3 and w==2]
    return {'raw_node_code':code,'raw_node_settings':settings,'inputs':inputs}


def pbw_graph_nodes(root):
    data=(root/'widget.pbw').read_bytes();body=chain.first(list(chain.pbfields(data)),1);nodes=[]
    for n,w,raw in chain.pbfields(body):
        if n!=5 or w!=2:continue
        fields=list(chain.pbfields(raw));output=name_from_wrapper(chain.first(fields,1) or b'')
        wrapper=chain.first(fields,2)
        level2=chain.first(list(chain.pbfields(wrapper)),2) if wrapper else None
        record=chain.first(list(chain.pbfields(level2)),5) if level2 else None
        if record:nodes.append({'output':output,**parse_graph_node(record)})
    return nodes

def effect_sources(root):
    data=(root/'effects.res').read_bytes();rtype,index_offset,toc=chain.res_header(data)
    names=chain.sidecar_map(root/'effects.res.ids',toc); by_hash={}
    for i,(toc_hash,off) in enumerate(toc):
        dh=data[off+27:off+43];stored=data[off+43:off+59]
        if stored!=toc_hash:raise ValueError(f'{root}: effect metadata hash mismatch at TOC {i}')
        by_hash[dh]=names[i]['name']
    count=struct.unpack_from('<I',data,index_offset)[0];p=index_offset+4;out={}
    for di in range(count):
        dh=data[p+4:p+20];raw,comp,off,rs=struct.unpack_from('<IIII',data,p+20)
        if dh not in by_hash:raise ValueError('orphan effect payload')
        header=rs-(comp if comp else raw)
        if comp:raise ValueError('compressed effect payload not expected')
        source=data[off+header:off+rs].decode('utf-8','replace')
        out[by_hash[dh]]=source;p+=36
    return out,sha(data)


def decode_delivery(root):
    meshes,scene_sha=pbx_meshes(root);pbw,pbw_sha=pbw_meshes(root,{m['path'] for m in meshes});effects,effects_sha=effect_sources(root);graph_nodes=pbw_graph_nodes(root);parameters=pbw_parameters(root);custom_parameters=pbw_custom_parameters(root)
    graph_outputs={n['output'] for n in graph_nodes};rows=[];errors=[];missing_graph_refs=[]
    for m in meshes:
        if m['path'] not in pbw:errors.append(f"missing PBW mesh object: {m['mesh']}");continue
        if m['effect'] not in effects:errors.append(f"missing effect source: {m['effect']}");continue
        src=effects[m['effect']]
        declarations=re.findall(r'uniform\s+(?:(?:lowp|mediump|highp)\s+)?\w+\s+(\w+)\s*;',src)
        samplers=sorted(set(re.findall(r'uniform\s+sampler\w*\s+(\w+)\s*;',src)))
        uniforms=sorted(set(declarations)-set(samplers)); pbw_bindings=pbw[m['path']]
        for binding in pbw_bindings:
            binding['source_graph_outputs']=[term for term in binding['source_terms'] if term in graph_outputs]
            missing_graph_refs.extend((m['mesh'],binding['uniform'],term) for term in binding['source_terms']
                if term.endswith(('.output','.outputX','.outColorR')) and term not in graph_outputs)

        pbw_names={x['uniform'] for x in pbw_bindings}; defaults=set(m['pbx_defaults'])
        engine={'u_MVPMatrix','u_resolution'}
        unresolved=[];unused=[];active=[];unused_material_inputs=[]
        for name in sorted(set(uniforms)-pbw_names-defaults-engine):
            decl_count=len(re.findall(r'uniform\s+(?:(?:lowp|mediump|highp)\s+)?\w+\s+'+re.escape(name)+r'\s*;',src))
            occ_count=len(re.findall(r'\b'+re.escape(name)+r'\b',src))
            item={'name':name,'declarations':decl_count,'occurrences':occ_count}
            if occ_count==decl_count:unused.append(item)
            else:active.append(item)
        if active:unresolved.extend(active)
        for name in sorted(pbw_names | (defaults-pbw_names)):
            decl_count=len(re.findall(r'uniform\s+(?:(?:lowp|mediump|highp)\s+)?\w+\s+'+re.escape(name)+r'\s*;',src))
            occ_count=len(re.findall(r'\b'+re.escape(name)+r'\b',src))
            if not decl_count or occ_count<=decl_count:unused_material_inputs.append(name)
        if unused_material_inputs:errors.append(f"{m['mesh']}: PBW/PBX material inputs not referenced by shader body: {unused_material_inputs}")
        extra=sorted(pbw_names-set(uniforms))
        if extra:errors.append(f"{m['mesh']}: PBW uniform names absent from effect declarations: {extra}")
        rows.append({'mesh':m['mesh'],'mesh_resource_path':m['path'],'material':m['material'],'effect':m['effect'],
            'shader_uniforms':uniforms,'shader_samplers':samplers,'pbw_bindings':pbw_bindings,
            'pbx_default_uniforms':m['pbx_defaults'],'pbw_overrides_pbx':sorted(pbw_names & defaults),
            'pbw_only':sorted(pbw_names-defaults),'pbx_only':sorted(defaults-pbw_names),
            'engine_uniforms':sorted(set(uniforms)&engine),'declaration_only_uniforms':unused, 'unused_material_inputs':unused_material_inputs,
            'active_unresolved_uniforms':unresolved})
    if len(meshes)!=7:errors.append(f'expected 7 PBX mesh attachments, found {len(meshes)}')
    if len(pbw)!=7:errors.append(f'expected 7 PBW mesh objects matched to PBX, found {len(pbw)}')
    if missing_graph_refs:errors.append(f'unresolved PBW graph-output references: {missing_graph_refs}')
    return {'delivery':root.name,'mesh_count':len(meshes),'pbw_mesh_object_count':len(pbw),
        'unresolved_graph_output_reference_count':len(missing_graph_refs),
        'pbw_uniform_binding_count':sum(len(x['pbw_bindings']) for x in rows),
        'source_hashes':{'scene.pbx':scene_sha,'widget.pbw':pbw_sha,'effects.res':effects_sha},
        'widget_parameter_count':len(parameters),'widget_parameters':parameters,
        'custom_parameter_count':len(custom_parameters),'custom_parameters':custom_parameters,
        'pbw_graph_node_count':len(graph_nodes),'pbw_graph_nodes':graph_nodes,'meshes':rows,'errors':errors}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('deliveries',nargs='+',type=Path);p.add_argument('--out',type=Path);a=p.parse_args()
    deliveries=[decode_delivery(x) for x in a.deliveries];errors=[f"{d['delivery']}: {e}" for d in deliveries for e in d['errors']]
    unresolved=[{'delivery':d['delivery'],'mesh':m['mesh'],'effect':m['effect'],'uniforms':m['active_unresolved_uniforms']} for d in deliveries for m in d['meshes'] if m['active_unresolved_uniforms']]
    result={'source_build':'RAMSES 27.0.140 / GitHash 30966','deliveries':deliveries,
      'summary':{'deliveries':len(deliveries),'meshes':sum(d['mesh_count'] for d in deliveries),
      'pbw_uniform_bindings':sum(d['pbw_uniform_binding_count'] for d in deliveries),
      'pbw_graph_node_records':sum(d['pbw_graph_node_count'] for d in deliveries),
      'widget_parameters':sum(d['widget_parameter_count'] for d in deliveries),
      'custom_parameters':sum(d['custom_parameter_count'] for d in deliveries),
      'unresolved_graph_output_references':sum(d['unresolved_graph_output_reference_count'] for d in deliveries),
      'active_unresolved_uniforms':sum(len(x['uniforms']) for x in unresolved)},'active_unresolved':unresolved,'errors':errors}
    out=json.dumps(result,indent=2,ensure_ascii=False)+'\n'
    if a.out:a.out.write_text(out,encoding='utf-8')
    print(out,end='')
    if errors:raise SystemExit(1)


if __name__=='__main__':main()
