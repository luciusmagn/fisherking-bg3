"""Class-specific graph walk shared by the compiled census and PAK verification.
A jump to the end of a node resumes at its children. The walk accepts all
roll results and quest states, so it only tests structural accessibility.
"""
def reachable(roots, edges, jumps, required, allowed):
    todo=list(roots)
    seen=set()
    while todo:
        key=todo.pop()
        if key in seen or key not in edges or required.get(key,set())-allowed:
            continue
        seen.add(key)
        todo.extend(edges[key])
        if key in jumps:
            target,point=jumps[key]
            if point==2:
                todo.extend(edges.get(target,[]))
            else:
                todo.append(target)
    return seen

def check_packed(nodes, rows, lookup, tag, val):
    classes=set(lookup.values())|{tag}
    roots=[k for k,n in nodes.items() if val(n,'Root')=='True']
    edges={k:[val(x,'UUID') for x in n.findall("children/node[@id='children']/children/node[@id='child']")] for k,n in nodes.items()}
    jumps={k:(val(n,'jumptarget'),int(val(n,'jumptargetpoint') or 0)) for k,n in nodes.items() if val(n,'jumptarget')}
    required={}
    for k,n in nodes.items():
        required[k]={val(x,'UUID') for group in n.findall("children/node[@id='checkflags']/children/node")
                     if val(group,'type')=='Tag' for x in group.findall("children/node[@id='flag']")
                     if val(x,'value')=='True' and val(x,'UUID') in classes}
    added={r['id'] for r in rows}
    accessible=reachable(roots,edges,jumps,required,{tag})
    missing=added-accessible
    if missing:
        raise ValueError(f"{rows[0]['scene']} requires an unrelated class or has no root path to {missing}")
    assert not reachable(roots,edges,jumps,required,set()).intersection(added)
    for k,options in edges.items():
        copies=[r['text'] for r in rows if r['id'] in options]
        assert len(set(copies))==len(copies),(k,copies)

