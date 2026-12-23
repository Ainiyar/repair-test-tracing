import multiprocessing as mp,cloudpickle,pickletools
v=mp.Value('i')
try:
 x=cloudpickle.dumps(v)
except RuntimeError as e:
 print('raised',type(e).__name__,str(e))
else:
 print('returned',x.hex())
 try: list(pickletools.genops(x))
 except ValueError as e:print('disassembly',str(e))
