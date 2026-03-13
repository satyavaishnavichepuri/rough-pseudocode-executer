SYNONYM_MAP = {
    # Termination
    "stop":"END","sto":"END","stp":"END","terminate":"END","trminate":"END",
    "termnate":"END","terminat":"END","finish":"END","fnish":"END","finsih":"END",
    "end":"END","quit":"END","exit":"END","halt":"END","done":"END","close":"END","bye":"END",
    # Assignment
    "set":"ASSIGN","assign":"ASSIGN","asign":"ASSIGN","assgin":"ASSIGN","let":"ASSIGN",
    "store":"ASSIGN","stoer":"ASSIGN","put":"ASSIGN","make":"ASSIGN","define":"ASSIGN","give":"ASSIGN",
    # Print
    "print":"PRINT","prnt":"PRINT","pritn":"PRINT","prnit":"PRINT","display":"PRINT",
    "displya":"PRINT","disply":"PRINT","show":"PRINT","shwo":"PRINT","output":"PRINT",
    "outpt":"PRINT","write":"PRINT","wrtie":"PRINT","writeln":"PRINT","say":"PRINT",
    "echo":"PRINT","log":"PRINT","reveal":"PRINT","emit":"PRINT",
    # Read
    "read":"READ","raed":"READ","reead":"READ","get":"READ","gett":"READ",
    "input":"READ","inpt":"READ","inptu":"READ","scan":"READ","scna":"READ",
    "fetch":"READ","receive":"READ","accept":"READ","ask":"READ","prompt":"READ",
    "take":"READ","collect":"READ",
    # Conditional
    "if":"IF","iff":"IF","when":"IF","check":"IF","whenever":"IF","provided":"IF",
    "else":"ELSE","otherwise":"ELSE","othrwise":"ELSE",
    "elif":"ELIF","elseif":"ELIF","else_if":"ELIF",
    "then":"THEN","thn":"THEN",
    "endif":"ENDIF","end_if":"ENDIF","fi":"ENDIF",
    # While
    "while":"WHILE","wile":"WHILE","whle":"WHILE","whilst":"WHILE",
    "endwhile":"ENDWHILE","end_while":"ENDWHILE","wend":"ENDWHILE","endloop":"ENDWHILE",
    # For
    "for":"FOR","fro":"FOR","iterate":"FOR",
    "from":"FROM","frm":"FROM","frmo":"FROM",
    "to":"TO","tto":"TO","through":"TO",
    "step":"STEP","by":"STEP",
    "endfor":"ENDFOR","end_for":"ENDFOR","next":"ENDFOR",
    # Boolean / logical
    "true":"TRUE","false":"FALSE","yes":"TRUE","no":"FALSE",
    "and":"AND","or":"OR","not":"NOT",
    # Noise words — empty string = drop silently
    "program":"","the":"","a":"","an":"","value":"","variable":"","var":"",
    "in":"","into":"","be":"","equal":"","up":"",
}

MULTIWORD_OPERATORS = [
    ("not equal to",          "!="),
    ("not equal",             "!="),
    ("greater than or equal", ">="),
    ("less than or equal",    "<="),
    ("greater or equal",      ">="),
    ("less or equal",         "<="),
    ("greater than",          ">"),
    ("less than",             "<"),
    ("multiplied by",         "*"),
    ("divided by",            "/"),
    ("to the power",          "**"),
    ("plus",                  "+"),
    ("minus",                 "-"),
    ("times",                 "*"),
    ("multiply",              "*"),
    ("divide",                "/"),
    ("modulo",                "%"),
    ("power",                 "**"),
]
