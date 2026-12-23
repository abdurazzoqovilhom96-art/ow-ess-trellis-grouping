import csv
def write(path,header,rows):
    tmp=path.with_suffix('.tmp')
    with tmp.open('w',encoding='utf-8-sig',newline='') as f:
        c=csv.writer(f)
        c.writerow(header.split())
        c.writerows(rows)
    tmp.replace(path)

