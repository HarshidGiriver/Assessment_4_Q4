from ICUAllocation import ICUAllocationSystem

def run_tests():
    # Setup infrastructure with 2 total available beds
    icu = ICUAllocationSystem(total_beds=2)

    # 1. Critical Patient Test
    res1 = icu.process_admission("P001", 70, 75, 150, 75, 39.5, ["Diabetes", "Hypertension"])
    print("Critical Patient Test Passed:", res1["status"] == "ALLOCATED" and res1["classification"] == "CRITICAL")

    # 2. Normal/Low Priority Patient Test
    res2 = icu.process_admission("P002", 30, 98, 72, 120, 36.8, [])
    print("Normal Patient Test Passed:", res2["status"] == "ALLOCATED" and res2["classification"] == "LOW")

    # 3. No ICU Beds Available / Competing Patients Test
    # This patient should go to waiting list because 2 beds are occupied
    res3 = icu.process_admission("P003", 45, 88, 110, 130, 37.0, ["Asthma"])
    print("No ICU Beds / Waiting List Test Passed:", res3["status"] == "WAITING_LIST")

    # 4. Emergency Case Override Test
    # This emergency record should bypass the waiting line and kick out the lowest non-emergency occupant (P002)
    res4 = icu.process_admission("P004", 50, 95, 80, 120, 36.5, [], is_emergency=True)
    print("Emergency Override Test Passed:", res4["status"] == "ALLOCATED_OVERRIDE" and "P002" in [p["patient_id"] for p in icu.waiting_list])

    # 5. Duplicate Patient ID Test
    res5 = icu.process_admission("P001", 25, 99, 70, 120, 36.6, [])
    print("Duplicate Patient Test Passed:", res5["status"] == "REJECTED" and res5["reason"] == "Duplicate patient ID")

    # 6. Invalid Oxygen Level Test
    res6 = icu.process_admission("P005", 25, 105, 70, 120, 36.6, [])
    print("Invalid Oxygen Level Test Passed:", res6["status"] == "REJECTED" and res6["reason"] == "Invalid oxygen level")

    # 7. Invalid Heart Rate Test
    res7 = icu.process_admission("P006", 25, 95, -10, 120, 36.6, [])
    print("Invalid Heart Rate Test Passed:", res7["status"] == "REJECTED" and res7["reason"] == "Invalid heart rate")

    # 8. Priority Boundary Values Verification
    # Boundary validation check for minimum classification floor values
    boundary_score_low = icu.calculate_priority_score(30, 98, 72, 120, 36.8, []) # Base normal scores
    print("Boundary Values Test Passed:", icu.classify_patient(boundary_score_low) == "LOW")

if __name__ == "__main__":
    run_tests()
