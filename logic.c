

/**
 * logic.c - Core simulation logic for Call Centre
 * This file is intended to be compiled into a shared library (DLL/SO)
 * and called by Python via ctypes.
 */

// Define return codes for status
#define STATUS_PROBATION 0
#define STATUS_PERMANENT 1
#define STATUS_TERMINATED 2

// Performance threshold
const float THRESHOLD = 75.0f;

/**
 * Calculates the current performance percentage.
 */
float calculate_performance(int answered, int total) {
    if (total == 0) return 100.0f; // Start at 100 or 0, let's say 100 for optimism
    return ((float)answered / (float)total) * 100.0f;
}

/**
 * Returns the status code based on percentage.
 * Logic: Permanent if >= 75%, otherwise Terminated after a minimum number of calls.
 */
int get_employee_status(int answered, int total) {
    if (total < 5) return STATUS_PROBATION; // Probation period for first 5 calls
    
    float perf = calculate_performance(answered, total);
    if (perf >= THRESHOLD) {
        return STATUS_PERMANENT;
    } else {
        return STATUS_TERMINATED;
    }
}

/**
 * Mock scenario selector.
 */
const char* get_call_scenario(int type_id) {
    switch(type_id % 3) {
        case 0: return "Bank Inquiry: Transaction Failure";
        case 1: return "Network Issue: Connection Dropout";
        case 2: return "Appliance Support: Washing Machine Error";
        default: return "General Support";
    }
}

