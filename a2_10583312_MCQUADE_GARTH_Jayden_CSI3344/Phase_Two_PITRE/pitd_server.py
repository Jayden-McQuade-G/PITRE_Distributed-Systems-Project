#import modules/libraries
import xmlrpc.server
import sqlite3


class PitdServer:
    #initilises the database on startup
    def __init__(self):
        try: 
            self.conn = sqlite3.connect('pitd.db')
            self.cursor = self.conn.cursor()
            print('Connected to pitd.db successfully')
        except sqlite3.OperationalError as error:
                print('failed to open pitd.db:', error) 
        self.create_database()
        self.seed_db()

    #Creates Database tables for taxpayers and payrecords
    def create_database(self):
        try:
            #Create Database tables
            self.cursor.execute("""CREATE TABLE IF NOT EXISTS taxpayers (
                                    tfn TEXT PRIMARY KEY,
                                    person_id TEXT,
                                    first_name TEXT,
                                    last_name TEXT,
                                    email TEXT,
                                    private_health TEXT)""")
            
            self.cursor.execute("""CREATE TABLE IF NOT EXISTS payrecords (
                                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                                    tfn TEXT,
                                    period TEXT,
                                    payyear TEXT,
                                    gross REAL,
                                    tax REAL,
                                    net REAL,
                                    FOREIGN KEY(tfn) REFERENCES taxpayers(tfn))""")
            self.conn.commit()
            print("Tables Created succesfully")
        
        except sqlite3.Error as error:
            print('Error creating database:', error)

    #seeds database with static testing data
    def seed_db(self):
        try:
            #Check tables are empty before seeding
            self.cursor.execute("SELECT EXISTS (SELECT 1 FROM taxpayers)")
            taxpayers_exist = self.cursor.fetchone()[0]

            self.cursor.execute("SELECT EXISTS (SELECT 1 FROM payrecords)")
            payrecords_exist = self.cursor.fetchone()[0]

            #Seed Tables
            if taxpayers_exist == False:
                self.cursor.execute("""INSERT INTO taxpayers (tfn, person_id, first_name, last_name, email, private_health) VALUES
                                    ('123456789', '123456', 'john', 'doe',  'johndoe@email.com', 'y'),
                                    ('987654321', '654321', 'jane', 'doe',  'janedoe@email.com', 'n')
                                    """)
                print("Seeded Taxpayers")

            if payrecords_exist == False:
                self.cursor.execute("""INSERT INTO payrecords (tfn, period, payyear, gross, tax, net) VALUES
                                    ("123456789", "01/07/2024", "2024", 2000, 400, 1600),
                                    ("123456789", "15/07/2024", "2024", 2100, 420, 1680),
                                    ("123456789", "29/07/2024", "2024", 1900, 380, 1520),
                                    ("123456789", "12/08/2024", "2024", 2050, 410, 1640),
                                    ("123456789", "26/08/2024", "2024", 1950, 390, 1560),

                                    ("987654321", "01/07/2024", "2024", 2500, 500, 2000),
                                    ("987654321", "15/07/2024", "2024", 2600, 520, 2080),
                                    ("987654321", "29/07/2024", "2024", 2550, 510, 2040),
                                    ("987654321", "12/08/2024", "2024", 2400, 480, 1920),
                                    ("987654321", "26/08/2024", "2024", 2450, 490, 1960),
                                    ("987654321", "09/09/2024", "2024", 2500, 500, 2000),
                                    ("987654321", "23/09/2024", "2024", 2550, 510, 2040),
                                    ("987654321", "07/10/2024", "2024", 2600, 520, 2080),
                                    ("987654321", "21/10/2024", "2024", 2700, 540, 2160),
                                    ("987654321", "04/11/2024", "2024", 2650, 530, 2120),
                                    ("987654321", "18/11/2024", "2024", 2750, 550, 2200),
                                    ("987654321", "02/12/2024", "2024", 2800, 560, 2240),
                                    ("987654321", "16/12/2024", "2024", 2900, 580, 2320),
                                    ("987654321", "30/12/2024", "2024", 2850, 570, 2280),
                                    ("987654321", "13/01/2025", "2024", 2950, 590, 2360),
                                    ("987654321", "27/01/2025", "2024", 3000, 600, 2400),
                                    ("987654321", "10/02/2025", "2024", 3100, 620, 2480),
                                    ("987654321", "24/02/2025", "2024", 3050, 610, 2440),
                                    ("987654321", "10/03/2025", "2024", 3150, 630, 2520),
                                    ("987654321", "24/03/2025", "2024", 3200, 640, 2560),
                                    ("987654321", "07/04/2025", "2024", 3250, 650, 2600),
                                    ("987654321", "21/04/2025", "2024", 3300, 660, 2640),
                                    ("987654321", "05/05/2025", "2024", 3350, 670, 2680),
                                    ("987654321", "19/05/2025", "2024", 3400, 680, 2720),
                                    ("987654321", "02/06/2025", "2024", 3450, 690, 2760),
                                    ("987654321", "16/06/2025", "2024", 3500, 700, 2800)""")
                print("Seeded Payrecords")
            self.conn.commit()
            print("database seeded successfully")
            
        except sqlite3.Error as error:
            print("Error seedingg database", error)

    #closes db and prints to terminal  ### Find out how to call automatically
    def close_db(self):
        self.conn.close()
        print('Database connection closed.')

    #returns tax payers details that match the provided tfn
    def get_taxpayer(self, tfn):
        try:
            self.cursor.execute("SELECT * FROM taxpayers WHERE tfn = ? ", (tfn,))
            taxpayer = self.cursor.fetchone()
            if taxpayer:
                print("Found taxpayer", tfn)
                return taxpayer
            print("No taxpayer found for", tfn)
            return False
        except sqlite3.Error as error:
            print("Error locating taxpayer for:", tfn, error)
            return False

    #returns all pay records that match the provided tfn
    def get_record(self, tfn):
        try:
            self.cursor.execute("SELECT * FROM payrecords WHERE tfn = ? ", (tfn,))
            payrecords = self.cursor.fetchall()
            if payrecords:
                print("Found payrecords", tfn)
                return payrecords
            print("No payrecord found for", tfn)
            return False
        except sqlite3.Error as error:
            print("Error locating payrecords for:", tfn, error)
            return False

    
#Create RPC Server
server = xmlrpc.server.SimpleXMLRPCServer(("localhost", 8000))
#(Comm Via LAN): server = server = xmlrpc.server.SimpleXMLRPCServer(("0,0,0,0", 8000))

pitd_server = PitdServer()
print("Server Running on Port: 8000")

#register functions/class instance to access
server.register_instance(pitd_server)
server.serve_forever()

