import os
from inbox_catchup.ingest import load_emails

RAW_DIR = os.path.join("data", "raw")
emails = load_emails(RAW_DIR)

threads = {}
folder = {}


def group_threads(email):


    for position, email in enumerate(emails, start=1):
        if email["references"]:
            thread_id = email["references"][0]

            if thread_id in threads:
                threads[thread_id].append(email)
             
            else:
                threads[thread_id] = []
                threads[thread_id].append(email)
            
    #   threads.update({"references": thread_id})

        else:
            thread_id = email["message_id"]
            threads[thread_id] = []
            threads[thread_id].append(email)

    return threads


if __name__ == "__main__":

   emails = load_emails("data/raw")
   threads =  group_threads(emails)

   print("Threads:", len(threads))
    
   total_emails = 0

   for label, thread_emails in threads.items():
    total_emails = len(thread_emails)+total_emails
    first_subject = thread_emails[0]["subject"]
    print(len(thread_emails), first_subject)
    
   print("Total emails:", total_emails)




   
    
              
   
   
      

  
     


    


