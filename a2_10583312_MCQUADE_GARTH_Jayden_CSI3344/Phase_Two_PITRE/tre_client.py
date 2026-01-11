#Import Libraries
import xmlrpc.client

#Connect to gto server
gto_server = xmlrpc.client.ServerProxy("http://localhost:9000")

#Calls function in gto_sever to calculate tre
#Input: income_tax_pairs=List, priv_health = "y"or"n"
#Output: Tax Return Estimate
def call_tre(income_tax_pairs, priv_health):
    tre = gto_server.client_call_tre(income_tax_pairs, priv_health)
    return tre

#Calls function in gto_sever to calculate tre using tax details in pitd
#Output: Tax Return Estimate
def call_tfn_tre(tfn, person_id, first_name, last_name, email, priv_health):
    tre = gto_server.client_call_tfn_tre(tfn, person_id, first_name, last_name, email, priv_health)
    return tre 

#Authenticates details exist in static valid_logins list
#Input: login details person ID and password
#Output: True False
def authenticate(person_id, password):
    valid_logins = [
        ['123456', 'password'],
        ['654321', 'wordpass']]
    for account in valid_logins:
        if account[0] == person_id and password == account[1]:
            return True
    return False


#Below:: Prompt Codes --------------------------------------------------------------------
# Prompt functions: Manage input/Output  

#Manages input/output of the login, loops until correct details inputted
def login_prompt():
    while True:    
        person_id = input('Type in 6-Digit person ID:\n')
        password = input('Type in password:\n')
        login_outcome = authenticate(person_id, password)
        if login_outcome == True:
            print('Login Successful \n')
            return person_id
        else:
            print('Login Failed, incorrect person ID or password \n')

#Manages collection of income tax pairs and Prive health
def incometax_prompt():
    income_tax_pairs = []
    count = 0
    while count < 26: #Maximum 26 income sources
        count = count + 1
        print("Enter each source of income and the tax withheld from that income on biweekly basis")
        print("Income Source " + str(count) + " out of 26")
        bi_income = input("Biweekly income (" + str(count) + "): $")
        tax_withheld = input("Tax_withheld (" + str(count) + "): $")
        income_tax_pairs.append([float(bi_income), float(tax_withheld)])
        moreincome = input("\nDo you have another Income to declare: Input 'y' or 'n' \n")
        while moreincome not in ('y', 'n'): #Loops Until Correct Input
            moreincome = input("Incorrect Input \nDo you have another Income to declare: Input 'y' or 'n' \n")
        if moreincome == 'n':
            break
    priv_health = input("\nDo you have Private Health Insurance Cover?: Input 'y' or 'n' \n")
    while priv_health not in ('y', 'n'): #Loops Until Correct Input
        priv_health = input("Incorrect Input \nDo you have Private Health Insurance Cover?: Input 'y' or 'n' \n")
    
    return income_tax_pairs, priv_health

#Displays the tre and person_id in a formatted display
def display_tre_prompt(tre, person_id):
    if tre == False:
        print("invalid Details, Unable to produce TRE")
        return
    print('\nTax Return Estimate Result: '+ str(person_id))
    print('TRE: $' + str(tre))
    if tre < 0:
        print("Owing to ATO")
    else:
        print("Refund by ATO ")

#Requests if user has a TFN ##Phase2
def has_tfn_prompt():
    question_tfn = input("Do you have a Tax File Number? \nplease enter 'y' or 'n': \n")
    while question_tfn not in ('y', 'n'):
        question_tfn = input("Incorrect Input***\nDo you have a Tax File Number?\nEnter 'y' or 'n': \n")
    return question_tfn

#Prompts the user for their tfn details ##Phase 2
#output: tfn, person_id, first_name, last_name, email, priv_health
def collect_taxpayer_details():
    tfn = input("Please enter your tfn: ")
    person_id = input("Please enter your 6-Digit person ID: ") #Redundant, collected on Login
    first_name = input("Please enter your first name: ").lower()
    last_name = input("Please enter your last name: ").lower()
    email = input("Please enter your email address: ").lower()
    priv_health = input("\nDo you have Private Health Insurance Cover?, enter 'y' or 'n': ")
    while priv_health not in ('y', 'n'):
        priv_health = input("Incorrect Input**\nDo you have Private Health Insurance Cover?, enter 'y' or 'n': ")
    return tfn, person_id, first_name, last_name, email, priv_health


#Prompt Control, takes input from user, calls relevent functions and displays output ##Phase2
def prompt():
    print('\nWelcome to the Tax Return Estimate System (TRE) \n ------------------------------------------ ')
    person_id = login_prompt()
    has_tfn = has_tfn_prompt()
    if has_tfn == 'y':
        tfn, person_id, first_name, last_name, email, priv_health = collect_taxpayer_details()
        tre = call_tfn_tre(tfn, person_id, first_name, last_name, email, priv_health)
    else:
        income_tax_pairs, priv_health = incometax_prompt()
        tre = call_tre(income_tax_pairs, priv_health)
    display_tre_prompt(tre, person_id)
    return

#Program Control
def main():
    prompt()
    return

RUN = main() #Run all code