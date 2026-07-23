#UUIDs

import json
import os
from datetime import date
import uuid

def load_workouts():
    if not os.path.exists('workouts.json'):
        with open('workouts.json', 'w') as f:
            json.dump([], f)
    
    with open('workouts.json', 'r') as f:
        workouts = json.load(f)

    return workouts

def create_workout(workout_type, notes):
    return {
        'id': str(uuid.uuid4()),
        'type': workout_type, 
        'date': str(date.today()), 
        'notes': notes
        }

def add_workout(workouts, workout):
    workouts.append(workout)

def save_workouts(workouts):
    with open('workouts.json', 'w') as f:
        json.dump(workouts, f, indent=4)

def view_workouts(workouts):

    if not workouts:
        print("\nNo workouts logged.\n")
        return False

    sorted_workouts = sorted(workouts, key=lambda w: w['date'], reverse=True)

    for i, workout in enumerate(sorted_workouts, start=1):
        print(f"{i}. {workout['type']} — {date.fromisoformat(workout['date']).strftime("%B %d, %Y")}. Additional notes: {workout['notes']}")

    return True

def menu():
    return input("Welcome to your workout journal! Select one of the following options:\n"
                 "1. Log a workout\n"
                 "2. View past workouts\n"
                 "3. Delete a past workout\n"
                 "4. Edit a past workout\n"
                 "5. Exit the program\n")

def delete_workout(choice, workouts):

    if not workouts:
        print("\nNo workouts logged.\n")
        return False

    sorted_workouts = sorted(workouts, key=lambda w: w['date'], reverse=True)
    
    selected = sorted_workouts[choice-1]
    selected_id = selected['id']

    confirmation = input(f"\nAre you sure you want to delete '{selected['type']} — {date.fromisoformat(selected['date']).strftime("%B %d, %Y")}'? This action cannot be undone. (yes/no)\n")
    if confirmation.lower() in ['yes', 'y']:
        for workout in workouts:
            if workout['id'] == selected_id:
                workouts.remove(selected)
                break
        save_workouts(workouts)
        view_workouts(workouts)
    elif confirmation.lower() in ['no', 'n']:
        return
    else:
        print("\nInvalid response. Please make sure you enter either yes or no. Returning to main program...\n")
        return

def confirmation_checker(choice, workouts):

    if not choice.isdigit():
        print("\nPlease enter a valid index\n")
        return None

    choice = int(choice)

    if choice < 1 or choice > len(workouts):
        print("\nPlease enter a valid index.\n")
        return None
    
    return choice

def edit_workout(choice, workouts):

    if not workouts:
        print("\nNo workouts logged.\n")
        return False
    
    sorted_workouts = sorted(workouts, key=lambda w: w['date'], reverse=True)

    selected = sorted_workouts[choice-1]
    selected_id = selected['id']

    workout_type = input(f"\nWhat workout was completed on {date.fromisoformat(selected['date']).strftime("%B %d, %Y")}? Or press enter to keep '{selected['type']}'.\n")
    notes = input(f"\nWhat additional notes would you like to add regarding the workout? Or press enter to keep '{selected['notes']}'.\n")

    for workout in workouts:
        if workout['id'] == selected_id:
            if not workout_type == '':
                workout['type'] = workout_type
            if not notes == '':
                workout['notes'] = notes

    print(f"Entry updated to: '{selected['type']} — {date.fromisoformat(selected['date']).strftime("%B %d, %Y")}. Additional notes: {selected['notes']}'")
    
    save_workouts(workouts)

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
            if not view_workouts(workouts):
                continue
            choice = input("\nPlease enter the index of the workout you wish to delete.\n")
            choice = confirmation_checker(choice, workouts)
            if choice is None:
                continue
            delete_workout(choice, workouts)
        elif choice == '4':
            if not view_workouts(workouts):
                continue
            choice = input("\nPlease enter the index of the workout you wish to edit.\n")
            choice = confirmation_checker(choice, workouts)
            if choice is None:
                continue
            edit_workout(choice, workouts)
        elif choice == '5':
            print("\nExiting program...\n")
            return
        else: 
            print("\nPlease ensure you enter a valid option\n")

main()