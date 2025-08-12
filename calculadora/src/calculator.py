
operaciones = {
    '+': lambda x, y: x + y,  # Suma de x + y que le llegan al diccionario por parametro
    # Una resta con lambda! resta x - y, donde los valores llegan por parametro
    '-': lambda x, y: x - y,
    # Una multiplicacion realizada con lamba, que multiplica x * y, donde los
    # valores son recibidos por parametro.
    '*': lambda x, y: x * y,
    # Una division de x / y donde los valores llegan por parametro
    '/': lambda x, y: "Error: División por cero" if y == 0 else x / y,
}


def calculate(num1, num2, operador):
    if operador in operaciones:
        return operaciones[operador](num1, num2)
    else:
        return "Operador no valido"

# Ejemplos de uso
# resultado1 = calculate(10, 5, +)   Suma: 10 + 5 = 15
# resultado3 = calculate(7, 3, - )    Multiplicación: 7 * 3 = 4
# resultado4 = calculate(7, 3, * )    Multiplicación: 7 * 3 = 21
# resultado5 = calculate(7, 0, / )    Division: 7 / 0 = Error
# resultado6 = calculate(4, 2, / )    Division: 4 / 2 = 2
