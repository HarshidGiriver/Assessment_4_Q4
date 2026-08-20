class ICUAllocationSystem:
    def __init__(self, total_beds=0):
        self.total_beds = total_beds
        self.allocated_beds = {} # Patient_ID -> Patient Data
        self.waiting_list = []   # List of patient dicts sorted by priority score
        self.processed_ids = set()

    def calculate_priority_score(self, age, oxygen, heart_rate, bp_systolic, temp, conditions):
        # Higher score means higher severity/priority
        score = 0
        
        # Oxygen level risks
        if oxygen < 80: score += 50
        elif oxygen < 90: score += 30
        elif oxygen < 95: score += 10
        
        # Heart rate risks
        if heart_rate < 40 or heart_rate > 140: score += 30
        elif heart_rate < 60 or heart_rate > 100: score += 15
        
        # Blood pressure risks
        if bp_systolic < 80 or bp_systolic > 180: score += 25
        elif bp_systolic < 100 or bp_systolic > 140: score += 10
        
        # Temperature risks
        if temp < 35.0 or temp > 39.0: score += 15
        
        # Age risks
        if age > 65 or age < 5: score += 15
        
        # Chronic conditions weight
        score += len(conditions) * 10
        
        return score

    def classify_patient(self, score):
        if score >= 80: return "CRITICAL"
        if score >= 50: return "HIGH"
        if score >= 25: return "MEDIUM"
        return "LOW"

    def process_admission(self, patient_id, age, oxygen, heart_rate, bp_systolic, temp, conditions, is_emergency=False):
        # 1. Validation Checks
        if patient_id in self.processed_ids:
            return {"status": "REJECTED", "reason": "Duplicate patient ID"}
        if not (0 <= oxygen <= 100):
            return {"status": "REJECTED", "reason": "Invalid oxygen level"}
        if not (0 <= heart_rate <= 300):
            return {"status": "REJECTED", "reason": "Invalid heart rate"}

        # 2. Score and Classification Calculation
        score = self.calculate_priority_score(age, oxygen, heart_rate, bp_systolic, temp, conditions)
        classification = self.classify_patient(score)
        
        patient_record = {
            "patient_id": patient_id,
            "classification": classification,
            "score": score,
            "is_emergency": is_emergency
        }

        self.processed_ids.add(patient_id)

        # 3. Emergency Override Logic
        if is_emergency:
            if len(self.allocated_beds) < self.total_beds:
                self.allocated_beds[patient_id] = patient_record
                return {"status": "ALLOCATED", "classification": classification, "score": score}
            else:
                # Displace lowest score non-emergency patient if possible
                lowest_allocated = None
                for pid, p in self.allocated_beds.items():
                    if not p["is_emergency"]:
                        if lowest_allocated is None or p["score"] < lowest_allocated["score"]:
                            lowest_allocated = p
                
                if lowest_allocated:
                    del self.allocated_beds[lowest_allocated["patient_id"]]
                    self.waiting_list.append(lowest_allocated)
                    self.waiting_list.sort(key=lambda x: (-x["is_emergency"], -x["score"]))
                    self.allocated_beds[patient_id] = patient_record
                    return {"status": "ALLOCATED_OVERRIDE", "classification": classification, "score": score}

        # 4. Standard Allocation Logic
        if len(self.allocated_beds) < self.total_beds:
            self.allocated_beds[patient_id] = patient_record
            return {"status": "ALLOCATED", "classification": classification, "score": score}
        else:
            self.waiting_list.append(patient_record)
            # Sort waiting list: Emergency first, then highest priority score
            self.waiting_list.sort(key=lambda x: (-x["is_emergency"], -x["score"]))
            return {"status": "WAITING_LIST", "classification": classification, "score": score}
