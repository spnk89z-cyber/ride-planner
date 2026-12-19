import sys
BUILD=int(sys.argv[1]) if len(sys.argv)>1 else 3
NATIVE=int(sys.argv[2]) if len(sys.argv)>2 else 3
src=open('/home/claude/rp/www/app.src.html').read().replace('/*CITIES*/',open('/home/claude/rp/cities.js').read()).replace('__BUILD__',str(BUILD))
open('/home/claude/rp/www/app.html','w').write(src)
open('/home/claude/rp/www/index.html','w').write(src.replace('<script>window.NATIVE_VC=window.NATIVE_VC||null;','<script>window.NATIVE_VC=%d;'%NATIVE,1))
print('web build',BUILD)
