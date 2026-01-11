#Import Libraries
import xmlrpc.server


class GtoServer:   #Class Place Holder
    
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


#Create RPC Server
server = xmlrpc.server.SimpleXMLRPCServer(("localhost", 9000))
gto_server = GtoServer()
print("Server Running on Port: 9000")


#register functions/class instance to access
server.register_instance(gto_server)
server.serve_forever()

