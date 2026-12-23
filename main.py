import requests
from job_class import Job


url = "https://jobsearch.api.jobtechdev.se/search"

municipality_codes = {
    'lulea' : '2580' ,
    'umea' : '2480' ,
    'stockholm' : '0180' ,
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


#! ---------- Function: CREATE JOBS ----------
def create_job(ad) :
    title = ad['headline']
    link = ad['webpage_url']

    salary = ad.get('salary_description')
    if salary is None or salary =="":
        salary = "Not specified"

    employer = ad.get('employer') or {}
    company = employer.get('name')
    if company is None or company == "" :
        company = "Not specified" 

    deadline = ad.get('application_deadline')
    if deadline is None or deadline == "" :
        deadline = "Not specified"
    else :
        deadline = deadline[:10]

    return Job(title, link, company, salary, deadline)




#! ---------- Function:  ----------
job_title=get_required_input("What job are you looking for? ")
city=(get_required_input("which city are you looking for job in? ")).lower()
while city not in municipality_codes :
    print("Sorry, this city is not supported. Try: lulea, umea, stockholm")
    city=(get_required_input("which city are you looking for job in? ")).lower()

number_of_ads= get_number("How many ads would you like to see? ")

jobs = search_jobs(job_title, city , number_of_ads)
if jobs is None:
    print("Search failed. Please try again later.")
# print(f"keys for jobs: {jobs[0].keys()}")

elif len(jobs) == 0 :
    print("NO jobs found for this search")
else:
    for number,job in enumerate(jobs, start=1):
        print(f"job{number}: {job['headline']}")
        print(job['webpage_url'])
        salary = job.get('salary_description')
        if salary is None or salary == "" :
            salary = "Not specified"
        print(f"Salary: {salary}")

        employer = job.get('employer') or {}
        company = employer.get('name')
        if company is None or company == "" :
            company = "Not specified" 
        print(f"Company: {company}")

        deadline = job.get('application_deadline')
        if deadline is None or deadline == "" :
            deadline = "Not specified"
        else :
            deadline = deadline[:10]
        print(f"application_deadline: {deadline}")







#! ---------- Function:  ----------
#! ---------- Function:  ----------
#! ---------- Function:  ----------
