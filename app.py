import datetime
import os
from flask import Flask, render_template, request
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

# This must be "create_app" to use the app factory pattern and not repeatedly create clients (returns app)
def create_app():

    app = Flask(__name__)
    # This is all my databases on mongoDB
    client = MongoClient(os.getenv("MONGODB_URI"))
    # This identifies the microblog database
    app.db = client.microblog

    @app.route("/", methods=["GET", "POST"])
    def home():

        # POST is specified in the Form method attribute in the html
        if request.method == "POST":
            entry_content = request.form.get("content") # name of textarea
            entry_date = datetime.datetime.now().strftime("%Y-%m-%d")
            print(f"POST:  {entry_content} {entry_date}")
            # "entries" below identifies the collection
            app.db.entries.insert_one({"content": entry_content, "date": entry_date})

        # GET runs automatically (because it was included in "methods" in the @app.route?)
        entries = app.db.entries.find({})
        entries_with_date = [
            (
                entry["content"],
                entry["date"],
                datetime.datetime.strptime(entry["date"],"%Y-%m-%d").strftime("%b %d")
            )
            for entry in entries
        ]
        kwargs = {"template_name_or_list":  "home.html",
                  "entries":                 entries_with_date}
        return render_template(**kwargs)
    return app

app = create_app()
if __name__ == '__main__':
    app.run()