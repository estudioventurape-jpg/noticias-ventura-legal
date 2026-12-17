# Simulación mensual simplificada. Integra: flujo 1.55% del sueldo; saldo 0.78% anual (cifras de prensa, SBS).
# Aporte 10% del sueldo al fondo. Rentabilidad 5% anual. Desde jun-2027. Transición: flujo baja lineal hasta 0 en jun-2034 (84 meses) en el esquema mixto.
def sim(sueldo, años, aporta=lambda m: True, mixta=True, F=0.0155, S=0.0078, r=0.05):
    n=años*12; rm=(1+r)**(1/12)-1; sm=S/12
    fondo_f=0; com_f=0          # se queda en flujo
    fondo_s=0; com_s=0          # migra (solo saldo afecto)
    for m in range(n):
        a = aporta(m)
        if a:
            fondo_f += sueldo*0.10; com_f += sueldo*F
            fondo_s += sueldo*0.10
            fl = F*max(0,1-m/84) if mixta else 0
            com_s += sueldo*fl
        fondo_f*=1+rm; fondo_s*=1+rm
        c=fondo_s*sm; fondo_s-=c; com_s+=c
    return round(com_f),round(fondo_f),round(com_s),round(fondo_s)
print("Lucía 28a, S/2500, 37 años siempre:", sim(2500,37))
print("Jorge 50a, S/6000, 15 años siempre:", sim(6000,15))
print("Rosa 35a, S/1800, 30 años, aporta solo años alternos (mitad):", sim(1800,30,aporta=lambda m:(m//24)%2==0))
print("Rosa aporta solo 8 de 30 años (al inicio):", sim(1800,30,aporta=lambda m:m<96))
print("Jorge 58a, S/6000, 7 años:", sim(6000,7))
