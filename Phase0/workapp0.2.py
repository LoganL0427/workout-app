#Delete workouts and some confirmation handling

import json
import os
from datetime import date

def load_workouts():
    if not os.path.exists('workouts.json'):
        with open('workouts.json', 'w') as f:
            json.dump([], f)
    
    with open('workouts.json', 'r') as f:
        workouts = json.load(f)

    return workouts

def create_workout(workout_type, notes):
    return {'type': workout_type, 'date': str(date.today()), 'notes': notes}

def add_workout(workouts, workout):
    workouts.append(workout)

def save_workouts(workouts):
    with open('workouts.json', 'w') as f:
        json.dump(workouts, f, indent=4)

def view_workouts(workouts):

    sorted_workouts = sorted(workouts, key=lambda w: w['date'], reverse=True)

    for i, workout in enumerate(sorted_workouts, start=1):
        print(f"{i}. {workout['type']} completed on {workout['date']}. Additional notes: {workout['notes']}")

def menu():
    return input("Welcome to your workout journal! Select one of the following options:\n"
                 "1. Log a workout\n"
                 "2. View past workouts\n"
                 "3. Delete a past workout\n"
                 "4. Exit the program\n")

def delete_workout(choice, workouts):
    sorted_workouts = sorted(workouts, key=lambda w: w['date'], reverse=True)
    
    selected = sorted_workouts[choice-1]
    workouts.remove(selected)
    save_workouts(workouts)
    view_workouts(workouts)

def confirmation_checker(choice, workouts):
    if not choice.isdigit():
        print("\nPlease enter a valid index\n")
        return None

    choice = int(choice)

    if choice < 1 or choice > len(workouts):
        print("\nPlease enter a valid index.\n")
        return None
    
    return choice

def main():
    workouts = load_workouts()
    while True:
        choice = menu()
        if choice == '1':
            workout_type = input("\nWhat type of workout did you complete?\n")
            notes = input("\nAre there any additional notes regarding the workout you would like to log?\n")
            workout = create_workout(workout_type, notes)
            add_workout(workouts, workout)
            save_workouts(workouts)
            print("\nWorkout successfully logged!\n")
        elif choice == '2':
            view_workouts(workouts)
        elif choice == '3':
            view_workouts(workouts)
            choice = input("\nEnter the index of the workout you wish to delete.\n")
            choice = confirmation_checker(choice, workouts)
            if choice is None:
                continue
            confirmation = input("\nAre you sure you want to delete this entry? This action cannot be undone. (yes/no)\n")
            if confirmation.lower() in ['yes', 'y']:
                delete_workout(choice, workouts)
            elif confirmation.lower() in ['no', 'n']:
                continue
            else:
                print("\nInvalid response. Please make sure you enter either yes or no. Returning to main program...\n")
        elif choice == '4':
            print("\nExiting program...\n")
            return
        else: 
            print("\nPlease ensure you enter a valid option\n")

main()