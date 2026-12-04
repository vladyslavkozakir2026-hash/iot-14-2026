def validate_json_structure(text: str) -> tuple[bool, str]:
    
    cleaned = text.strip()

    if not cleaned:
        return False, "Помилка: JSON-текст порожній."
    
    if cleaned[0] not in "{[" or cleaned[-1] not in "]}":
        return False, "Помилка: JSON має починатися з '{' або '[' і закінчуватися '}' або ']'."
    
    stack = [] #стек "{}" та "[]" для перевірки правильності розстановки дужок
    
    pairs = {"}" : "{", "]" : "["}
    
    in_string = False #перевірка чи всередині рядка, бо якщо в рядку, то усе що завгодно допускається записувати
    
    escape = False #захист від схованої лапки у рядку та від самовільного завершення рядка
    
    last_significant = ""

    for index, char in enumerate(cleaned):

        if in_string:
            if escape:
                escape = False #гаситься escape s і не зачіпаються лапки
            elif char == "\\":
                escape = True #поновлюється буфер escape, який захистить наступний символ якщо то лапки
            elif char =='"':
                in_string = False
                last_significant = '"' #позначаєм завершення тексту
            continue #skip all of the str content, as it is irrelevant to the validation
            
        if char.isspace():
            continue

        if char == '"':
            if last_significant not in "{[,:":
                return False, f"Помилка на позиції {index}: неочікувані лапки після '{last_significant}'"
            in_string = True
        
        #якщо є відкриваюча дужка, додаємо в стек
        elif char in "{[":
            stack.append(char)
            last_significant = char
        
        #якщо закриваюча дужка- дістаємо верхню зі стеку і звіряєм з pair
        elif char in"]}":
            if last_significant in ",:":
                return False, f"Помилка на позиції {index}: некоректний символ '{last_significant}' перед '{char}'"
            if not stack:
                return False, f"Помилка на позиції {index}: зайва закриваюча дужка '{char}'"
            if stack.pop() != pairs[char]:
                return False, f"Не та дужка '{char}' на позиції {index}"
            last_significant = char
        
        elif char == ":":
            if last_significant != '"':
                return False, f"Помилка на позиції {index}: перед ':' має стояти ключ у лапках"
            last_significant = char
        
        elif char == ",":
            if last_significant in "{[:,":
                return False, f"Помилка на позиції {index}: зайва кома після '{last_significant}'"
            last_significant = char
            
        else:
            last_significant= char #для того щоб забувати про старі значеня {,[]:} щоб вони не були актуальні
    
    #на випадок завершеної перевірки вмісту json файлу
    if in_string == True:
        return False, "Незакриті лапки"
    if stack:
        return False, f"Залишилися незакриті дужки : {stack}"
    
    return True, "ОК" #програма ніде не поперхнулась --> True