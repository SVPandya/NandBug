import sys
import os


# same parser from Project 10
keywordTable = ["class", "constructor", "function", "method", "field", "static", "var", "int", "char", "boolean", "void", "true", "false", "null", "this", "let", "do", "if", "else", "while", "return"]
symbolTable = ["{", "}", "(", ")", "[", "]", ".", ",", ";", "+", "-", "*", "/", "&", "|", "<", ">", "=", "~"]

global xmlText
global varDecCount
xmlText = ""
varDecCount = -1 #start at -1 so that the index of the first var dec is 0
global vmText
vmText = ""
global className
className = ""
global labelCountt
labelCount = 0

class SymbolTable:
    def __init__(self):
        self.classTable = {}
        self.subroutineTable = {}

        self.staticCount = 0
        self.fieldCount = 0
        self.argCount = 0
        self.varCount = 0
    
    def startSub(self):
        self.subroutineTable = {}
        self.argCount = 0
        self.varCount = 0
    def defineSymbol(self, name, symbolType, kind):
        if kind == "static":
            self.classTable[name] = (symbolType, kind, self.staticCount) #add symbol to the class symbol table with data type, kind of variable, and index
            self.staticCount += 1
        elif kind == "field":
            self.classTable[name] = (symbolType, kind, self.fieldCount) #field count this time for field symbols
            self.fieldCount += 1
        elif kind == "arg":
            self.subroutineTable[name] = (symbolType, kind, self.argCount) #arg count this time for arg symbols
            self.argCount += 1
        elif kind == "var":
            self.subroutineTable[name] = (symbolType, kind, self.varCount) #var count this time for var symbols
            self.varCount += 1
    def getKindOf(self, name):
        if name in self.subroutineTable:
            return self.subroutineTable[name][1] #index 1 stores the kidn of variable 
        elif name in self.classTable:
            return self.classTable[name][1]
        else:
            return None
    def getTypeOf(self, name):
        if name in self.subroutineTable:
            return self.subroutineTable[name][0] #index 0 stores the type of variable
        elif name in self.classTable:
            return self.classTable[name][0]
        else:
            return None
    def getIndexOf(self, name):
        if name in self.subroutineTable:
            return self.subroutineTable[name][2]
        elif name in self.classTable:
            return self.classTable[name][2]
        else:
            return None
    @staticmethod
    def kindToSegment(kind):
        if kind == "static":
            return "static"
        elif kind == "field":
            return "this"
        elif kind == "arg":
            return "argument"
        elif kind == "var":
            return "local"



def writeVMPush(segment, index):
    global vmText
    vmText += f"push {segment} {index}\n"

def writeVMPop(segment, index):
    global vmText
    vmText += f"pop {segment} {index}\n"

def writeVMMath(math):
    global vmText
    vmText += f"{math}\n"

def writeOp(operation):
    global vmText
    if operation == "+":
        writeVMMath("add")
    elif operation == "-":
        writeVMMath("sub")
    elif operation == "*":
        vmText += "call Math.multiply 2\n" #multiply the last 2 things on the stack
    elif operation == "/":
        vmText += "call Math.divide 2\n"#divide the last 2 things on the stack
    # just turn the symbols into math
    elif operation == "&":
        writeVMMath("and")
    elif operation == "|":
        writeVMMath("or")
    elif operation == "<":
        writeVMMath("lt")
    elif operation == ">":
        writeVMMath("gt")
    elif operation == "=":
        writeVMMath("eq")


# removes comments at the end of a line by finding // and removing everything up until the next line
def removeLineComments(line):
    if line.find("//") != -1:
        return line[:line.find("//")]
    else:
        return line

# removes inline comments by removing everything between /* and */ but only if everything is not inside a string since it should otherwise be considered a string constant
def removeInLineComment(line):
    startIndex = line.find("/*")
    endIndex = line.find("*/")
    if startIndex != -1 and endIndex != -1:
        # check if the "/*" and "*/" are in a string by counting the number of quotation marks before the startIndex and endIndex, if it's even then they are not in a string
        if line[:startIndex].count('"') % 2 == 0 and line[:endIndex].count('"') % 2 == 0:
            return line[:startIndex] + line[endIndex+2:]
        else:
            return line
    else:
        return line
    
# removes multiline comments similar to the removeInLineComment method but goes through all the code and not just per line
def removeMultiLineComments(allCode):
    while allCode.find("/*") != -1 and allCode.find("*/") != -1:
        startIndex = allCode.find("/*")
        endIndex = allCode.find("*/")
        #check if the "/*" and "*/" are in a string by counting the number of quotation marks before the startIndex and endIndex, if it's even then they are not in a string
        if (allCode[:startIndex].count('"') % 2 == 0) and (allCode[:endIndex].count('"') % 2 == 0):
            allCode = allCode[:startIndex] + allCode[endIndex+2:] #go around the comment
        else:
            break
    return allCode

# def getCategory(token):
#     # category can be field, static, var, arg, class, subroutine
#     if token in ["field", "static"]:
#         if (token == "field"):
#             symbolTable.append(f"this {countingIndex}") #put the index here
#             countingIndex += 1
#         elif (token == "static"):
#             symbolTable.append(f"static {countingIndex}") #same here (counting index)
#             countingIndex += 1
#         print(symbolTable, countingIndex)
#         return token
#     elif token in ["class"]:
#         return "class"
#     elif token in ["var"]:
#         return "var"
#     elif token in ["arg"]:
#         return "arg"
#     else:
#         return "subroutine"

    
# write the XML for one token based on what type it is
def oneTokenXML(token):
    global xmlText
    if token in keywordTable:
        xmlText += (f"<keyword> {token} </keyword>\n")
    elif token in symbolTable:
        xmlText += (f"<symbol> {token} </symbol>\n")
    elif token.isdigit():
        xmlText += (f"<intConst> {token} </intConst>\n")
    elif token[0] == '"' and token[-1] == '"':
        xmlText += (f"<stringConst> {token[1:-1]} </stringConst>\n")
    else:
        xmlText += (f"<identifier> {token} </identifier>\n")
        # print(f"name: {token}")
        # print(f"category: {getCategory(token)}")

# main function to be called that compiles the entire class and actually gets the class variables and subroutines
def compileClass(i, SymbolTableObj):
    global xmlText, className
    xmlText += "<class>\n"
    #class, then class name, then {
    oneTokenXML(newTokens[i]); 
    i += 1
    className = newTokens[i]
    oneTokenXML(newTokens[i])
    i+=1
    oneTokenXML(newTokens[i])
    i+=1
    # include some recursive call here for the inbetween stuff in the entire class
    while newTokens[i] in ["static", "field"]: #actually run thorugh class-level variables
        i = declareClassVars(i, SymbolTableObj)
    while newTokens[i] in ["constructor", "function", "method"]: #recursive calls for all the subroutines
        i = subroutineDec(i, SymbolTableObj)
    oneTokenXML(newTokens[i]); 
    i += 1 
    xmlText += "</class>\n"
    return i


# compiles one term by recursively calling itself if there are nested terms and also compiles expressions if there are any in the term and returns the index of the next token
def doOneTerm(i, SymbolTableObj):
    global xmlText, vmText, className
    xmlText += "<term>\n"
    token = newTokens[i]
    #check for int constant
    if token.isdigit():
        writeVMPush("constant", int(token))
        oneTokenXML(token)
        i += 1

    # same for string constant
    elif token[0] == '"' and token[-1] == '"':
        string = token[1:-1]
        writeVMPush("constant", len(string))
        vmText += "call String.new 1\n"

        for character in string:
            writeVMPush("constant", ord(character)) #need to push the ascii value of the character onto the stack since it doesn't take the actual character and needs an int
            vmText += "call String.appendChar 2\n" #append each char to the string

        oneTokenXML(token)
        i += 1

    # same thing for any keyword constant
    elif token == "true":
        writeVMPush("constant", 0)
        writeVMMath("not")
        oneTokenXML(token)
        i += 1
    elif token == "false" or token == "null":
        writeVMPush("constant", 0)
        oneTokenXML(token)
        i += 1
    elif token == "this":
        writeVMPush("pointer", 0)
        oneTokenXML(token)
        i += 1

    #check for expressions
    elif token == "(":
        oneTokenXML(token) #open parenthesis
        i += 1
        i = doOneExpression(i, SymbolTableObj)
        oneTokenXML(newTokens[i]) #close parenthesis
        i += 1

    # unary op
    elif token in ["-", "~"]:
        oneTokenXML(token) #get the unary operator first?
        i += 1
        i = doOneTerm(i, SymbolTableObj)
        if token == "-":
            writeVMMath("neg")
        elif token == "~":
            writeVMMath("not")

    # identifiers
    else:
        oneTokenXML(token)
        i += 1
        # actually go thorugh the array
        if newTokens[i] == "[":
            kind = SymbolTableObj.getKindOf(token)
            index = SymbolTableObj.getIndexOf(token)
            segment = SymbolTable.kindToSegment(kind)
            writeVMPush(segment, index) #push the variable onto the stack
            oneTokenXML(newTokens[i]) #open bracket
            i += 1
            i = doOneExpression(i, SymbolTableObj)
            writeVMMath("add") #add the index to the base address of the array
            writeVMPop("pointer", 1) #pop the address we want to access into pointer 1
            writeVMPush("that", 0) #push the value at that address onto the stack
            oneTokenXML(newTokens[i]) #close bracket
            i += 1

        #call a subroutine
        elif newTokens[i] == "(":
            writeVMPush("pointer", 0)
            oneTokenXML(newTokens[i]) #open parenthesis
            i += 1
            argCount, i = doLotsOfExpressions(i, SymbolTableObj)
            oneTokenXML(newTokens[i]) #close parenthesis
            i += 1
            vmText += f"call {className}.{token} {argCount + 1}\n" #method call on the current class so we need to include the implicit this argument

        # the method subroutine call like class.method
        elif newTokens[i] == ".":
            oneTokenXML(newTokens[i]) #get the period
            i += 1
            methodName = newTokens[i]
            oneTokenXML(methodName) #method name
            i += 1
            oneTokenXML(newTokens[i]) #open parenthesis
            i += 1
            kind = SymbolTableObj.getKindOf(token)
            if kind is not None: #if token is a variable, then it's a method call on the variable
                segment = SymbolTable.kindToSegment(kind)
                index = SymbolTableObj.getIndexOf(token)
                writeVMPush(segment, index) #push the variable onto the stack
                callTarget = f"{SymbolTableObj.getTypeOf(token)}.{methodName}"
                argCount, i = doLotsOfExpressions(i, SymbolTableObj)
                vmText += f"call {callTarget} {argCount + 1}\n"
            else:
                # just a static fucntion call
                callTarget = f"{token}.{methodName}"
                argCount, i = doLotsOfExpressions(i, SymbolTableObj)
                vmText += f"call {callTarget} {argCount}\n"
            oneTokenXML(newTokens[i]) #close parenthesis
            i += 1
        else:
            kind = SymbolTableObj.getKindOf(token)
            segment = SymbolTable.kindToSegment(kind)
            index = SymbolTableObj.getIndexOf(token)
            writeVMPush(segment, index)
    xmlText += "</term>\n"
    return i
    

# compiles one expression term-by-term and returns the index of the next token
def doOneExpression(i, SymbolTableObj):
    global xmlText
    xmlText += "<expression>\n"
    # compile the term here
    i = doOneTerm(i, SymbolTableObj)
    # print(f"{newTokens[i-1]}", end=" ")
    while newTokens[i] in ["+", "-", "*", "/", "&", "|", "<", ">", "="]: #if you ahve operations and a term after the operation
        operator = newTokens[i]
        oneTokenXML(operator)
        # print(f"{newTokens[i]}", end=" ")
        i += 1
        i = doOneTerm(i, SymbolTableObj)
        writeOp(operator)
        
    xmlText += "</expression>\n"
    # print("NEW EXPRESSION")
    # print("")
    return i

# compiles a bunch of expressions in a row separated by commas by calling doOneExpression and returns the index of the next token
def doLotsOfExpressions(i, SymbolTableObj):
    global xmlText
    xmlText += "<expressionList>\n"
    count = 0
    if newTokens[i] != ")":
        i = doOneExpression(i, SymbolTableObj)
        count = 1
        while newTokens[i] == ",":
            oneTokenXML(newTokens[i])
            i+=1
            i = doOneExpression(i, SymbolTableObj)
            count +=1
    xmlText+= "</expressionList>\n"
    return count, i


# declares class variables like static or field
def declareClassVars(i, SymbolTableObj):
    global xmlText
    # global varDecCount
    # global vmText
    xmlText += "<classVarDec>\n"
    kind = newTokens[i]
    oneTokenXML(newTokens[i]) #static or field
    i+= 1
    typeVar = newTokens[i]
    oneTokenXML(newTokens[i]) #type
    i+= 1
    name = newTokens[i]
    SymbolTableObj.defineSymbol(name, newTokens[i-1], newTokens[i-2]) #define the symbol in the symbol table with the name, type, and category
    oneTokenXML(newTokens[i]) #var name
    i+= 1

    # varDecCount = 0
    # for j in range(3):
    #     if (oneTokenXML(newTokens[i]) == "var"):
    #         varDecCount += 1
    #         print(f"varDecCount: {varDecCount}")
    #         vmText += f"push this {varDecCount-1}\n" #push the variable onto the stack
    #     oneTokenXML(newTokens[i]); 
        # i += 1  # static/field, then type, then varName, then ;
    while newTokens[i] == ",":
        # if (oneTokenXML(newTokens[i]) == "var"):
        #     varDecCount += 1
        #     print(f"varDecCount: {varDecCount}")
        #     vmText += f"push this {varDecCount-1}\n" #push the variable onto the stack
        # comma and the next token
        oneTokenXML(newTokens[i])
        i+= 1
        name = newTokens[i]
        SymbolTableObj.defineSymbol(name, typeVar, kind)
        oneTokenXML(newTokens[i])
        i+= 1
    # if (vmText != ""):
        # print(vmText)
    oneTokenXML(newTokens[i]) #semicolon at the end
    i += 1
    print(f"i count: {i}")
    xmlText += "</classVarDec>\n"
    return i

# parses a list of different paremeters recursively when a function is declared and returns the index of the next token
def paramList(i, SymbolTableObj):
    global xmlText
    xmlText += "<parameterList>\n"
    while newTokens[i] != ")":
        type = newTokens[i]
        oneTokenXML(type)
        i+= 1
        name = newTokens[i]
        SymbolTableObj.defineSymbol(name, type, "arg") #define the parameter as an argument
        oneTokenXML(name)
        i+= 1

        if (newTokens[i] == ","):
            oneTokenXML(newTokens[i])
            i+= 1
    xmlText += "</parameterList>\n"
    return i

# compiles everything inside a subroutine like variables and statements and returns the index of the next token after the closing braces
def insideSubroutine(i, SymbolTableObj, subName, subType):
    global xmlText, vmText, className
    xmlText += "<subroutineBody>\n"
    oneTokenXML(newTokens[i]) #open braces
    i +=1
    # get all variables
    while (newTokens[i] == "var"):
        i = compileVarDecs(i, SymbolTableObj)
    vmText += f"function {className}.{subName} {SymbolTableObj.varCount}\n"
    if subType == "constructor":
        vmText += f"push constant {SymbolTableObj.fieldCount}\n"
        vmText += "call Memory.alloc 1\n"
        vmText += "pop pointer 0\n"
    elif subType == "method":
        vmText += "push argument 0\n"
        vmText += "pop pointer 0\n"
    # nothing needed for just a function since there is no implicit this or memory allocation 
    i = parseStatements(i, SymbolTableObj)
    oneTokenXML(newTokens[i]) #closing braces
    i+=1
    xmlText+= "</subroutineBody>\n"
    return i

# declares the subroutine and calls insideSubroutine to compile everything inside the subroutine and returns the index of the next token
def subroutineDec(i, SymbolTableObj):
    global xmlText
    subType = newTokens[i] #is it a constructor or function
    SymbolTableObj.startSub()
    if newTokens[i] == "method": #check before advancing i
        SymbolTableObj.argCount = 1
    xmlText += "<subroutineDec>\n"
    #first method, then return type, then name, then parenthesis symbol
    
    oneTokenXML(newTokens[i])
    i += 1
    oneTokenXML(newTokens[i]) #return type
    i += 1
    subName = newTokens[i]
    oneTokenXML(newTokens[i]) #actual func name
    i += 1
    oneTokenXML(newTokens[i]) #open parenthesis
    i+=1

    i = paramList(i, SymbolTableObj) 
    oneTokenXML(newTokens[i]) #closing parenthesis
    i+= 1
    # everything else inside the function/subroutine
    i = insideSubroutine(i, SymbolTableObj, subName, subType)
    xmlText+= "</subroutineDec>\n"
    return i

# compiles variable declarations inside a subroutine and returns the index of the next token after the semicolon
def compileVarDecs(i, SymbolTableObj):
    global xmlText
    xmlText += "<varDec>\n"
    var = newTokens[i]
    oneTokenXML(var) #var
    i += 1
    typeVar = newTokens[i]
    oneTokenXML(typeVar) #type
    i += 1
    name = newTokens[i]
    oneTokenXML(name) #name
    i+=1
    SymbolTableObj.defineSymbol(name, typeVar, "var") #define the variable in the symbol table with the name, type, and "var" as the kind
    
    while newTokens[i] == ",": #while there are more var decs
        oneTokenXML(newTokens[i])
        i+=1
        name = newTokens[i]
        oneTokenXML(name)
        i+= 1
        SymbolTableObj.defineSymbol(name, typeVar, "var")
    oneTokenXML(newTokens[i]) #semicolon
    i += 1
    xmlText += "</varDec>\n"
    return i

# compiles a let statement and returns the index of the next token while compiling everything inside the let
def compileLet(i, SymbolTableObj):
    global xmlText
    xmlText += "<letStatement>\n"
    oneTokenXML(newTokens[i]) #let
    i+=1
    varName = newTokens[i]
    oneTokenXML(varName) #var name
    i+=1
    isArray = False
    if newTokens[i] == "[":
        isArray = True
        kind = SymbolTableObj.getKindOf(varName)
        segment = SymbolTable.kindToSegment(kind)
        index = SymbolTableObj.getIndexOf(varName)
        writeVMPush(segment, index)
        oneTokenXML(newTokens[i]) #open bracket
        i+=1
        # set i to the actual expression compilation
        i = doOneExpression(i, SymbolTableObj)
        writeVMMath("add") #add the index to the address of the array
        oneTokenXML(newTokens[i]) #end bracket
        i+=1
    oneTokenXML(newTokens[i]) # assign var (=)
    i+=1
    # again set i to the actual expression compilation
    i = doOneExpression(i, SymbolTableObj)

    if isArray:
        # store value into array[index]
        writeVMPop("temp", 0)
        writeVMPop("pointer", 1) # set that to base+offset
        writeVMPush("temp", 0)
        writeVMPop("that", 0)
    else:
        kind = SymbolTableObj.getKindOf(varName)
        segment = SymbolTable.kindToSegment(kind)
        index = SymbolTableObj.getIndexOf(varName)
        writeVMPop(segment, index)

    oneTokenXML(newTokens[i]) #semicolon
    i+=1
    xmlText += "</letStatement>\n"
    return i


# compiles if and else statements and returns the index of the next token while compiling everything inside recursively
def compileIf(i, SymbolTableObj):
    global xmlText, vmText, labelCount
    xmlText += "<ifStatement>\n"
    x = labelCount
    labelCount += 1
    oneTokenXML(newTokens[i]) #if
    i+=1
    oneTokenXML(newTokens[i]) #open parenthesis
    i+=1
    # again set i to the actual expression compilation
    i = doOneExpression(i, SymbolTableObj)
    varName = newTokens[i-3]
    oneTokenXML(newTokens[i]) #close parenthesis
    i+=1
    vmText += f"if-goto IF_TRUE{x}\n"
    vmText += f"goto IF_FALSE{x}\n"
    vmText += f"label IF_TRUE{x}\n"
    oneTokenXML(newTokens[i]) #open braces
    i+=1
    # compile all statements here
    i = parseStatements(i, SymbolTableObj)
    oneTokenXML(newTokens[i]) #close braces
    i+=1
    if newTokens[i] == "else":
        vmText += f"goto IF_END{x}\n"
        vmText += f"label IF_FALSE{x}\n"
        oneTokenXML(newTokens[i]) #else
        i+=1
        oneTokenXML(newTokens[i]) #open braces
        i+=1
        # compile all statements here
        i = parseStatements(i, SymbolTableObj)
        oneTokenXML(newTokens[i]) #close braces
        i+=1
        vmText += f"label IF_END{x}\n"
    else:
        vmText += f"label IF_FALSE{x}\n"
    xmlText+= "</ifStatement>\n"
    return i

# compiles while statements while doing everything inside recursively and returns index of next token
def compileWhile(i, SymbolTableObj):
    global xmlText, vmText, labelCount
    xmlText += "<whileStatement>\n"
    x = labelCount
    labelCount += 1
    vmText += f"label WHILE_EXP{x}\n"
    oneTokenXML(newTokens[i]) #while
    i+=1
    oneTokenXML(newTokens[i]) #open parenthesis
    i+=1
    # again set i to the actual expression compilation
    i = doOneExpression(i, SymbolTableObj)
    oneTokenXML(newTokens[i]) #close parenthesis
    i+=1
    vmText += f"not\n"
    vmText += f"if-goto WHILE_END{x}\n"

    oneTokenXML(newTokens[i]) #open braces
    i+=1
    # compile all statements here
    i = parseStatements(i, SymbolTableObj)
    oneTokenXML(newTokens[i]) #close braces
    i+=1
    vmText += f"goto WHILE_EXP{x}\n"
    vmText += f"label WHILE_END{x}\n"

    xmlText+= "</whileStatement>\n"
    return i

# compiles do statements by compiling the expression of the subroutine and returns the index of the next token
def compileDo(i, SymbolTableObj):
    global xmlText, vmText, className
    xmlText += "<doStatement>\n"
    oneTokenXML(newTokens[i]) #do
    i+=1
    name1 = newTokens[i]
    # call subroutine
    oneTokenXML(name1) #name
    i+=1
    numArgs = 0
    if newTokens[i] == ".":
        oneTokenXML(newTokens[i]) #period
        i+=1
        name2 = newTokens[i]
        oneTokenXML(name2) #name
        i+=1
        kind = SymbolTableObj.getKindOf(name1)
        if kind is not None: #if name1 is a variable, then it's a method call on the variable
            segment = SymbolTable.kindToSegment(kind)
            index = SymbolTableObj.getIndexOf(name1)
            writeVMPush(segment, index)
            callTarget = f"{SymbolTableObj.getTypeOf(name1)}.{name2}"
            numArgs = 1  #name1 itself counts as arg 0
        else:
            #name1 is the class name so this is just a static function call
            callTarget = f"{name1}.{name2}"
    else: #method call on the current class
        writeVMPush("pointer", 0)
        callTarget = f"{className}.{name1}"
        numArgs = 1

    oneTokenXML(newTokens[i]) #open parenthesis
    i+=1
    # actually go through the statement here
    argCount, i = doLotsOfExpressions(i, SymbolTableObj)
    numArgs += argCount
    oneTokenXML(newTokens[i]) #close parenthesis
    i += 1
    oneTokenXML(newTokens[i]) #semicolon
    i += 1
    vmText += f"call {callTarget} {numArgs}\n"
    vmText += "pop temp 0\n"  #remove the return value since do statements don't use it
    xmlText += "</doStatement>\n"
    return i

# compiles return statements by compiling the expression if and returns the index of the next token
def compileReturn(i, SymbolTableObj):
    global xmlText, vmText
    xmlText += "<returnStatement>\n"
    oneTokenXML(newTokens[i]) #return
    i+=1
    if (newTokens[i] != ";"):
        # again set i to the actual expression compilation
        i = doOneExpression(i, SymbolTableObj)
    else:
        writeVMPush("constant", 0) #push 0 since this is a void function that doesn't return anything
    oneTokenXML(newTokens[i]) #semicolon
    i+=1
    vmText += "return\n"
    xmlText+="</returnStatement>\n"
    return i

# goes through multiple statements like let, if, while, do, return and compiles them by calling their corresponding functions
def parseStatements(i, SymbolTableObj):
    global xmlText
    xmlText += "<statements>\n"
    while newTokens[i] in ["let", "if", "while", "do", "return"]:
        if newTokens[i] == "let":
            i = compileLet(i, SymbolTableObj)
        elif newTokens[i] == "if":
            i = compileIf(i, SymbolTableObj)
        elif newTokens[i] == "while":
            i = compileWhile(i, SymbolTableObj)
        elif newTokens[i] == "do":
            i = compileDo(i, SymbolTableObj)
        elif newTokens[i] == "return":
            i = compileReturn(i, SymbolTableObj)
    xmlText += "</statements>\n"
    return i


sys.argv
if len(sys.argv) != 2:
    sys.exit(1)

# get file name
fileName = sys.argv[1]
startingCharIndex = -1
endingCharIndex = -1

tokens = []

path = sys.argv[1]

# check if it's a file or a directory and get all the jack files in the directory
if os.path.isfile(path):
    files = [path]
elif os.path.isdir(path):
    files = []
    for file in os.listdir(path):
        if file.endswith(".jack"):
            fullPath = os.path.join(path, file)
            files.append(fullPath)
else:
    sys.exit(1)

# go through each jack file and remove all comments first, tokenize, and then compile by calling compileClass
for fileName in files:
    symbolTableObj = SymbolTable()
    symbolTableObj.startSub()
    xmlText = ""
    vmText = ""
    labelCount = 0
    tokens = []
    with open(fileName, 'r') as file:
        jackCode = file.read()
        jackCode = removeMultiLineComments(jackCode)
        for line in jackCode.splitlines():
            line = removeLineComments(line)
            line = removeInLineComment(line)
            if line.strip() != "":
                # split the line into tokens by whitespace but doesn't string constants
                inString = False
                currentToken = ""
                for char in line:
                    if char == '"':
                        inString = not inString
                        currentToken += char

                    elif inString:
                        currentToken += char

                    elif char in symbolTable:
                        if currentToken != "":
                            tokens.append(currentToken)
                            currentToken = ""
                        tokens.append(char)

                    elif char.isspace():
                        if currentToken != "":
                            tokens.append(currentToken)
                            currentToken = ""

                    else:
                        currentToken += char
                if currentToken != "":
                    tokens.append(currentToken)

        # split all tokens by all symbols other than string constantss
        newTokens = []
        for token in tokens:
            if token[0] != '"' and token[-1] != '"': #if the token is not a string constant, split it by symbols
                splitTokens = [token]
                for symbol in symbolTable:
                    tempTokens = []
                    for splitToken in splitTokens:
                        if symbol in splitToken:
                            #split the token into more tokens if it has a symbol in it
                            splitTokens2 = splitToken.split(symbol)
                            #the symbol is its own token
                            for i in range(len(splitTokens2)-1):
                                tempTokens.append(splitTokens2[i])
                                tempTokens.append(symbol)
                            tempTokens.append(splitTokens2[-1])
                        else:
                            tempTokens.append(splitToken)
                    splitTokens = tempTokens
                for t in splitTokens:
                    if t != "":
                        newTokens.append(t)
            else:
                newTokens.append(token)

        
    # write xml to the file
    i = compileClass(0, symbolTableObj)
    baseName = os.path.basename(fileName)
    outputFile = os.path.join(os.path.dirname(fileName), baseName.replace(".jack", ".vm"))
    with open(outputFile, "w") as f:
        f.write(vmText)