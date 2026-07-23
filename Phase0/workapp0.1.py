#Bare bones of the fitness app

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
    for workout in workouts:
        print(f"{workout['type']} completed on {workout['date']}. Additional notes: {workout['notes']}")

def menu():
    return input("Welcome to your workout journal! Select one of the following options:\n"
                 "1. Log a workout\n"
                 "2. View past workouts\n"
                 "3. Exit the program\n")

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
            print("\nExiting program...\n")
            return
        else: 
            print("\nPlease ensure you enter a valid option\n")

main()