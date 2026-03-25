###################################################################

##CREATE CONNECTION

import mysql.connector
from prettytable import PrettyTable
from mysql.connector import Error
#from contextlib import contextmanager


def create_conn():
	connection = mysql.connector.connect(
		host="localhost",
		user="root",
		password="password"
		)
	cursor = connection.cursor()
	return connection, cursor

x=create_conn()

conn=x[0]
curs=x[1]

###################################################################

##LIST ALL DATABASES

def showDbs(curs):
	curs.execute("SHOW DATABASES")
	rows=curs.fetchall()
	for row in rows:
		print(row)

showDbs(curs)
###################################################################

##CREATE DATABASE

def createDb(curs, dbName):

	createDbStr="CREATE DATABASE IF NOT EXISTS " + dbName

	curs.execute(createDbStr)

	return dbName

#createDb(curs, "anotherNewDB")
	


###################################################################

##USE DATABASE

def useDb(curs, dbName):

	useDbStr="USE "+ dbName + ";"
	
	curs.execute(useDbStr)

	conn.commit()

	curs.execute("SELECT DATABASE();")

	rows = curs.fetchall()

	print("You are using this database: ")

	for row in rows:
		print(row)
	
	conn.commit()

	return curs

useDb(curs, "newdb")
###################################################################

##CREATE TABLE

def create_table(tblName, *args, curs=curs):

	numArgs=len(args)

	curs.execute("DROP TABLE IF EXISTS tbl" + tblName)

	#CREATE STRING FOR TABLE NAME eg tblSim

	tblTitle="tbl"+tblName

	tblStr="CREATE TABLE IF NOT EXISTS " + tblTitle + "(" + tblName + "Id int not null auto_increment primary key,"

	#ADD FIELD NAMES TO CREATE TABLE STATEMENT

	for arg in args:
		tblStr+=arg + ","

	tblStr=tblStr[:-1]

	tblStr+=");"

	print(tblStr)

	curs.execute(tblStr)

	#RETURN CREATE TABLE STATEMENT

	return numArgs,tblTitle, args	

newTbl=create_table("Sim","sim varchar(255)","userSimId int")

###################################################################
##INSERT VALUES INTO TABLE

#numArgs IS NUMBER OF FIELDS
numArgs=newTbl[0]

#tblTitle eg tblSim
tblTitle=newTbl[1]

#argVals IS TUPLE OF FIELDS
argVals=newTbl[2]

print("numArgs ",numArgs)
print("tblTitle ",tblTitle)

##To INSERT MORE THAN ONE SET OF VALUES (USE WITH curs.executemany) USE longArgList from func below
	
def insTblVals(tblName, numArgs, *args, curs=curs):

	print("arg vals: ",argVals)
	longArgList=[]

	i=0

	numValSets=0
	
	for i in range(0, len(args), numArgs):
		print("i: ",i)
		shortArgList=[]
		numValSets+=1
		for j in range(i,i+numArgs):
			# ADD VALUES FOR EACH SET OF FIELDS TO shortArgList
			shortArgList.append(args[j])
			print("shortArgList: ",shortArgList)
		#MAKE shortArgList into a tuple, create a list of tuples, each tuple containing one set of field values
		longArgList.append(tuple(shortArgList))	
	
	if len(longArgList)==1:
		longArgList=longArgList[0]	
	print("longArgList: ",longArgList)
	print("numValSets: ",numValSets)


	#print("last tuple in longArgList: ",longArgList[lenLongArgList-1])		
		
	return longArgList, numValSets
			
def listFieldNames(*argVals):

	fieldNameList=[]
	#CREATE LIST OF FIELDS WITHOUT variable types
	for arg in argVals:
		argSplit=arg.split()
		fieldNameList.append(argSplit[0])
	return fieldNameList

#CREATE INSERT INTO TABLE fields values STATEMENT

b=insTblVals('Sim', numArgs, '654321','1','643215','2')

longArgList=b[0]
print("LongArgList type: ",(type(longArgList)))

#NUMBER OF SETS OF VALUES TO BE INSERTED INTO TABLE

numValSets=b[1]

fieldNameList=listFieldNames(*argVals)

def insertIntoTbl(tblName, fieldNameList):

	tblTitle="tbl"+tblName

	insIntoTblStr="INSERT INTO " + tblTitle + " ("

	for fieldName in fieldNameList:
		insIntoTblStr+=fieldName + ","

	insIntoTblStr=insIntoTblStr[:-1]

	insIntoTblStr+=")"

	return insIntoTblStr	

d=insertIntoTbl("Sim",fieldNameList)

print("insIntoTblStr: ",d)


#CREATE VALUES STRING (VALUES ($s,$s) WITH CORRECT NUMBER OF $S TO GO WITH INSERT INTO TABLE STATEMENT

def createValStr(tblTitle,numArgs):
	phList=[]
	for i in range(numArgs):
		phList.append('%s,')
	lastS=phList[-1]
	lastS=lastS.rstrip(',')
	phList.pop()
	phList.append(lastS)
	print("phList: ",phList)
	valStr=" VALUES ("
	for i in range(len(phList)):
		valStr+=phList[i]
	valStr+=")"
	return valStr
	

e=createValStr(tblTitle,numArgs)
print("ValStr: ",e)
#FINISHED INSERT INTO TABLE VALUES s$,s$ STATEMENT

def completeInsertStatement(insIntoTblStr,valStr):
	completeInsStr=insIntoTblStr+valStr
	return completeInsStr

completeInsStr=completeInsertStatement(d,e)

print("completeInsStr: ",completeInsStr)


print("exStatemt: ",completeInsStr, longArgList)

print("No. of sets of values: ",numValSets)

print("longArgList type: ",(type(longArgList)))

print("longArgList length: ",(len(longArgList)))

#EXECUTE INSERT INTO TABLE VALUES s$,s$ STATEMENT TOGETHER WITH LIST OF SETS OF VALUES TO BE ENTERED

if isinstance(longArgList,tuple):
	curs.execute(completeInsStr,longArgList)
else:
	curs.executemany(completeInsStr,longArgList)

#GET RESULTS OF EXECUTION OF STATEMENT
	
curs.fetchall()

#SAVE TABLE

conn.commit()

print(f"{curs.rowcount} rows inserted successfully.")

selSims="SELECT * FROM tblSim"

curs.execute(selSims)

rows=curs.fetchall()

conn.commit()

##DISPLAY TABLE

# Get column names from cursor.description
column_names = [desc[0] for desc in curs.description]


# Create a PrettyTable with column head
table = PrettyTable()
table.field_names = column_names


# Add rows to the table
for row in rows:
	table.add_row(row)

print(table)
		



