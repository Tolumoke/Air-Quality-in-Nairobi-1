from pprint import PrettyPrinter

import pandas as pd
from IPython.display import VimeoVideo
from pymongo import MongoClient


# NOTE THAT: Before we can do anything else, we need to bring in pandas (which we won't use until the very end), pprint (a module that lets us see the data in an understandable way),
# and PyMongo (a library for working with MongoDB databases).

# Data comes to us in lots of different ways, and one of those ways is in a database. A database is a collection of data.
# A database server is where the database resides; it can be accessed using a client.
# Without a client, a database is just a collection of information that we can't work with, because we have no way in.

pp = PrettyPrinter(indent=2)                          # We use PrettyPrinter to make the information (usually in dictionary format) in the MongoDB database, cleaner to read
client = MongoClient(host="localhost", port=27017)    # host="localhost" only if the server is your own machine, otherwise, locate it in the cloud server provided, something like:
                                                        # host = "192.60.3.2"

# Semi-structured Data
# Databases are designed to work with either structured data or semi-structured data. In this part of the course, we're going to be working with databases that contain semi-structured data.
# Data is semi-structured when it has some kind of organizing logic, but that logic can't be displayed using rows and columns.
# Your email account contains semi-structured data if it’s divided into sections like Inbox, Sent, and Trash.
# If you’ve ever seen tweets from Twitter grouped by hashtag, that’s semi-structured data too. Semi-structured data is also used in sensor readings, which is what we'll be working with here.

pp.pprint(list(client.list_databases()))    # list_databases is an iterator, it helps us pull out only the
                                            #  needed items, their names, and sizes on disk; per time

db = client["air-quality"]
for collection in list(db.list_collections()):
    print(collection["name"])                 # To view only the names of each of the collections in the database
                                           # Note "list_collections()" is also an iterator


list(db.list_collections())[2]   # To view the various properties of the collection we're interested in

nairobi = db["nairobi"]

nairobi.count_documents({})     # How many documents are there in the nairobi collection
                                    # Why embed the {} in the (), is it also an argument?

result = nairobi.find_one({})     # Here, we want to know how: How does a document look in this collection?
pp.pprint(result)                           # Again, what is it about this {}? It appears it's common with all the
                                               # methods that have to do with Mongodb-related documents

# To know how many sites are there in the metadata of this collection

nairobi.distinct("metadata.site")

# To know which of these sites above we should work with
site_6 = nairobi.count_documents({"metadata.site": 6})
site_29 = nairobi.count_documents({"metadata.site": 29})
print("Documents from site 6:", site_6)
print("Documents from site 29:", site_29)       # What if we have hundreds of sites, doing this'll be laborious
                                                    # See better way as in the cell below


# If you have many metadata sites, this is a much easier way to get the information in them

result = nairobi.aggregate(
    [
        {"$group": {"_id": "$metadata.site", "count": {"$count": {}}}}
    ]
)
pp.pprint(list(result))


# This shows us which distinct measurements in the collections exists, apart from temperature
# so we'd know which one of them to work with

nairobi.distinct("metadata.measurement")

result = nairobi.find({"metadata.measurement": "P2"}).limit(3)
pp.pprint(list(result))


result = nairobi.aggregate(
    [
        {"$group": {"_id": "$metadata.measurement", "count": {"$count": {}}}}
    ]
)
pp.pprint(list(result))


result = nairobi.aggregate(
    [
        {"$match": {"metadata.site": 6}},
        {"$group": {"_id": "$metadata.measurement", "count": {"$count": {}}}}
    ]
)
pp.pprint(list(result))


# For site 29

result = nairobi.aggregate(
    [
        {"$match": {"metadata.site": 29}},
        {"$group": {"_id": "$metadata.measurement", "count": {"$count": {}}}}
    ]
)
pp.pprint(list(result))

# Import

result = nairobi.find(
    {"metadata.site": 29, "metadata.measurement": "P2"},
    projection={"P2": 1, "timestamp": 1, "_id": 0}
)
pp.pprint(result.next())

# Read records from your result into the DataFrame df. Be sure to set the index to "timestamp".

df = pd.DataFrame(result).set_index("timestamp")
df.head()





# Air Quality in Nairobi 1 & 2 have been committed alongside the capstone assignment (Air Quality in Dar es Salaam TZ)
# Watch out for Air Quality for Nairobi 3 & 4.