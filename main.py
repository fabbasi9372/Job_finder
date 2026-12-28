import requests
from job_class import Job
import csv
import os
url = "https://jobsearch.api.jobtechdev.se/search"

municipality_codes = { 
    'lulea': '2580','pitea': '2581','boden': '2582','kalix': '2514',
    'haparanda': '2583','alvsbyn': '2560','gallivare': '2523','kiruna': '2584',
    'umea': '2480','stockholm': '0180','goteborg': '1480','malmo': '1280',
    'uppsala': '0380','linkoping': '0580','orebro': '1880','vasteras' : '1980' ,
}

#! ---------- Function: GET REQUIRED INPUT ----------
def get_required_input(prompt):
    user_answer = input(prompt).strip()
    while user_answer=="":
        print("This field can not be empty. Please try again!")
        user_answer = input(prompt).strip()
    return user_answer

#! ---------- Function: GET NUMBER ----------
def get_number(prompt):
    answer = get_required_input(prompt)
    while not answer.isdigit() or int(answer)== 0 :
        print("Please enter a number greater than 0, for example 5. ")
        answer = get_required_input(prompt)
    answer = int(answer)
    return answer 

#! ---------- Function: SEARCH JOBS ----------
def search_jobs(job_title,city,limit):
    params = {
        'q' : job_title,
        'municipality' : municipality_codes[city] ,
        'limit' : limit
    }
    try:
        response = requests.get(url=url,params=params,timeout=15)
        data = response.json()
        return data['hits']
    
    except requests.exceptions.RequestException:
        print("Could not connect. Check your internet connection.")
        return None
    # print(response.status_code)
    # print(data.keys())
#! ---------- Function: SHOW JOBS ----------
def show_jobs(jobs):
    if jobs is None:
        print("Search failed. Please try again later.")
    # print(f"keys for jobs: {jobs[0].keys()}")
    elif len(jobs) == 0 :
        print("NO jobs found for this search")
    else:
        for number,ad in enumerate(jobs, start=1):
            job = create_job(ad)
            print(f"job{number}: {job.title}")
            print(job.link)
            print(f"Salary: {job.salary}")
            print(f"Company: {job.company}")
            print(f"application_deadline: {job.deadline}")
            print(f"City: {job.city}")
            print(f"Ad ID: {job.ad_id}")
            print(f"Apply Information: {job.apply_info}")

#! ---------- Function: CREATE JOBS ----------
def create_job(ad) :
    title = ad['headline']
    link = ad['webpage_url']
    salary = ad.get('salary_description')  or "Not specified"
    employer = ad.get('employer') or {}
    company = employer.get('name')  or "Not specified"
    deadline = ad.get('application_deadline')  or "Not specified"
    if deadline != "Not specified":
        deadline = deadline[:10]
    # if deadline is None or deadline == "" :
    #     deadline = "Not specified"
    # else :
    #     deadline = deadline[:10]
    address = ad.get('workplace_address') or {}
    city = address.get('city')  or "Not specified"
    ad_id = ad['id']
    details = ad.get('application_details') or {}
    apply_info = details.get('email') or details.get('url') or "Not specified"

    return Job(title, link, company, salary, deadline,city,ad_id,apply_info)

#! ---------- Function: SAVE JOBAS ----------
def save_jobs(job_list, filename):
        with open(filename, "w", newline="", encoding="utf-8-sig") as AF_file:
            writer = csv.writer(AF_file)
            writer.writerow(["Title", "Company", "City", "Ad ID", "Link", "Apply info", "Deadline", "Salary"])
            for job in job_list:
                writer.writerow([job.title, job.company, job.city, job.ad_id, job.link, job.apply_info, job.deadline, job.salary])

def make_filename(job_title, city):
    name = f"{job_title}_{city}"
    safe_name = ""
    for char in name:
        if char.isalnum() or char == "_":
            safe_name += char
        elif char == " ":
            safe_name += "_"
    return safe_name.lower() + ".csv"

#! ---------- Function: SAVE APPLIED JOBS ----------
def save_applied_jobs(applied_jobs):
    file_is_new = not os.path.exists("applied.csv")
    with open("applied.csv", "a", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        if file_is_new:
            writer.writerow(["Title", "Company", "City", "Ad ID", "Link", "Apply info", "Deadline", "Salary"])
        for job in applied_jobs:
            writer.writerow([job.title, job.company, job.city, job.ad_id, job.link, job.apply_info, job.deadline, job.salary])
#! ----------------------------------------------------------------

job_title=get_required_input("What job are you looking for? ")
city=(get_required_input("which city are you looking for job in? ")).lower()
while city not in municipality_codes :
    cities_text = ", ".join(municipality_codes.keys())
    print(f"Sorry, this city is not supported. Try: {cities_text}")
    city=(get_required_input("which city are you looking for job in? ")).lower()

number_of_ads= get_number("How many ads would you like to see? ")

jobs = search_jobs(job_title, city , number_of_ads)
show_jobs(jobs)

csv_name = make_filename(job_title, city)
if jobs:
    job_list = []
    for ad in jobs:
        job = create_job(ad)
        job_list.append(job)
    save_jobs(job_list, csv_name)
    print(f"Saved to {csv_name}")

    answer = input("Which ads did you apply to? Enter numbers like 1,3 (or press Enter for none): ").strip()
    numbers = []
    for part in answer.split(","):
        part = part.strip()
        if part.isdigit() and 1 <= int(part) <= len(job_list) and int(part) not in numbers:
            numbers.append(int(part))
    applied_jobs = []
    for number in numbers:
        applied_jobs.append(job_list[number - 1])
    if applied_jobs:
        save_applied_jobs(applied_jobs)
        print(f"Saved {len(applied_jobs)} applied job(s) to applied.csv")
   








