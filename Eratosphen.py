while True:
    number = input("Введите число")
    try:
        number = int(number)
    except ValueError:
        print("Неверный ввод")
        continue
    
    massive = [1] * (number+1)
    massive[0] = 0
    massive[1] = 0
    for i in range(2, int((float(number)**0.5)+1)):
        if bool(massive[i]):
            for j in range(i**2, number+1, i):
                print(j)
                massive[j] = 0 
                
    res = [prosto for prosto, other in enumerate(massive) if other == 1]
    print(res)
   