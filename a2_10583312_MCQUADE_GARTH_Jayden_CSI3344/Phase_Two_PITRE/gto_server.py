#Import Libraries
import xmlrpc.server
import xmlrpc.client

#Connect to gto server
pitd_server = xmlrpc.client.ServerProxy("http://localhost:8000")
#(Connect to server on LAN at this IP):  pitd_server = xmlrpc.client.ServerProxy("http://10.1.62.45:8000")   #"10.1.62.45" Change to any Target IP on LAN

class GtoServer:
    #Calculates the tax_refund estimate, applying tax rates based on income
    def tax_refund_estimate(self, taxable_income, tax_withheld, priv_health):
        net_income = taxable_income - tax_withheld
        #Calculate Tax 
        if taxable_income <= 18200:
             tax = 0
        elif taxable_income <= 45000:
            tax = (taxable_income - 18200) * 0.19
        elif taxable_income <= 120000:
            tax = (taxable_income - 45000) * 0.325 + 5092
        elif taxable_income <= 180000:
            tax = (taxable_income - 120000) * 0.37 + 29467
        elif taxable_income > 180000:
            tax = (taxable_income -180000) * 0.45 + 51667

        ml = taxable_income * 0.02  #2% of taxable income
        mls = 0                     #N% depending on income bracket
        if taxable_income >= 90001 and priv_health == 'n': 
            if taxable_income < 105001:
                mls = taxable_income  * 0.01
            elif taxable_income < 140001:
                mls = taxable_income * 0.0125
            else:
                mls = taxable_income * 0.015

        tre = taxable_income - net_income - tax - ml - mls
        return tre

    #Locates paymentrecords within the PITD database, associated with tfn, totals the amounts.
    #Output: Total taxable income and tax withheld
    def tfn_retrieve_taxincome(self, tfn):
        records = pitd_server.get_record(tfn)
        if records == False:
            print("record request failed: ", tfn)
            return 0, 0

        print("Located records: ", tfn)
        taxable_income = 0
        tax_withheld = 0
        for payment in records:
            taxable_income = taxable_income + payment[4]
            tax_withheld = tax_withheld + payment[5]
        return taxable_income, tax_withheld

    #authenticates that details provided match the tax payer in the db ##Phase 2
    #output True or False 
    def authenticate_details(self, tfn, person_id, first_name, last_name, email, priv_health):
        details = pitd_server.get_taxpayer(tfn)
        if details == False:
            return False
        elif details[1] == person_id:
            if details[2] == first_name:
                if details[3] == last_name:
                    if details[4] == email:
                        if details[5] == priv_health:
                            return True
        return False

    #called by client + pre_proccesses the client input before passing it to the tax_refund estimate 
    #input list of income and tax withheld biweekly pays, private heath statas = 'y' or 'n'
    #outputs the tre (recieved from tre function) 
    def client_call_tre(self, income_tax_pairs, priv_health):
        taxable_income =0
        tax_withheld = 0
        for record in income_tax_pairs:
            taxable_income = taxable_income + record[0]
            tax_withheld = tax_withheld + record[1]
        tre = self.tax_refund_estimate(taxable_income, tax_withheld, priv_health)
        return tre
    
    #called by Client (user has a tfn), preproccesses input and accesses data from PITD
    #Ensures the data inputted matches the database, formats the data to calulate the tax retrun estimate
    #outputs the tre (recieved from tre function) 
    def client_call_tfn_tre(self, tfn, person_id, first_name, last_name, email, priv_health):
        if self.authenticate_details(tfn, person_id, first_name, last_name, email, priv_health) == False: #Check inputted details are valid
            return False  
        taxable_income, tax_withheld = self.tfn_retrieve_taxincome(tfn)
        tre = self.tax_refund_estimate(taxable_income, tax_withheld, priv_health)
        return tre


#Create RPC Server
server = xmlrpc.server.SimpleXMLRPCServer(("localhost", 9000))
gto_server = GtoServer()
print("Server Running on Port: 9000")


#register functions/class instance to access
server.register_instance(gto_server)
server.serve_forever()

