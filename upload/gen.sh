k=$1; sub=${2:-98}; meta=${3:-no_support}
python3 -c "
import json,subprocess,sys
d=json.loads(subprocess.check_output(['python3','mk.py','$k'],cwd='/home/claude/shiftbots/upload/..' if False else None) if False else open('/dev/stdin').read())
d['sub']='$sub'; d['meta']='$meta'.split(',')
print(open('fill.js.tpl').read().replace('__DATA__', json.dumps(d)))
" < <(cd .. && python3 upload/mk.py $k)
