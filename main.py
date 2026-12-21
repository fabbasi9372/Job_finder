


def get_required_input(prompt):
    user_answer = input(prompt).strip()
    while user_answer=="":
        print("This field can not be empty. Please try again!")
        user_answer = input(prompt).strip()
    return user_answer


job_title= get_required_input("What job are you looking for? ")
city= get_required_input("which city are you looking for job in? ")
number_of_ads= get_required_input("How many ads would you like to see? ")
