
#! ---------- Function: GET REQUIRED INPUT ----------
def get_required_input(prompt):
    user_answer = input(prompt).strip()
    while user_answer=="":
        print("This field can not be empty. Please try again!")
        user_answer = input(prompt).strip()
    return user_answer

#! ---------- Function:  ----------
#! ---------- Function:  ----------
#! ---------- Function:  ----------
#! ---------- Function:  ----------



#! ---------- Function: GET NUMBER ----------
def get_number(prompt):
    answer = get_required_input(prompt)
    while not answer.isdigit() or int(answer)== 0 :
        print("Please enter a number greater than 0, for example 5. ")
        answer = get_required_input(prompt)
    answer = int(answer)
    return answer 





job_title= get_required_input("What job are you looking for? ")
city= get_required_input("which city are you looking for job in? ")
number_of_ads= get_number("How many ads would you like to see? ")
