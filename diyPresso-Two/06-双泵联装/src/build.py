"""Rebuild a separate 06 assembly. 03 stays the control, including its test criteria."""
import pair,csv,shutil
import generate
out=pair.OUT
items,meta,moves=pair.build()
meta.update(version='06',pump_face='泵身')
shutil.copyfile(pair.ROOT.parent/'out/trace.csv',out/'trace.csv')
generate.build((items,meta),out)
with (out/'点位对照.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['泵型','接口','03 X','03 Y','06 X','06 Y','模拟抱孔直径 mm','由泵端面起沿轴距离 mm','用途'])
    for row in moves:w.writerow(row+['候选件试配，不得用于实际钻孔'])
with (out/'checks.txt').open('a') as f:f.write('06：继承 03 版已验证的状态机回放。双泵主体为第五版尺寸派生的解析包络，非制造几何；支座和阀件位置是假设。\n')
