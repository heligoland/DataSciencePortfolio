# ***** PSEUDOCODE *****
#
# IMPORT math module
# DISPLAY description of investment and bond calculators respectively
# 
# BEGIN
#   PROMPT user for choice (investment or bond)
#
#   IF user_input == "investment" or "Investment" or "INVESTMENT" THEN
#       PROMPT user for Principal amount (inv_principal)
#       PROMPT user for Rate of interest (inv_rate) 
#       PROMPT user for Time period  (years) as (inv_period)
#       PROMPT user for choice (compound vs simple interest) as (inv_interest_type)
#       
#       IF inv_interest_type == "simple" or "Simple" or "SIMPLE" THEN
#           CALCULATE inv_simple_roi = inv_principal * (1 + ((inv_rate/100) * inv_period))
#           PRINT "Your total earnings after " {inv_period} " years will be: R" {inv_simple_roi}
#       ELSE IF inv_interest_type == "compound" or "Compound" or "COMPOUND" THEN
#           CALCULATE inv_compound_roi = inv_principal * math.pow((1 + (inv_rate/100)), inv_period)
#           PRINT "Your total ROI after " {inv_period} " years will be: R" {inv_compound_roi}
#       ELSE
#           PRINT "Your choice is invalid."
#
#   ELSE IF user_input == "bond" or "Bond" or "BOND" THEN
#       PROMPT user for Principal amount (bond_principal)
#       PROMPT user for Rate of interest (bond_rate)
#       PROMPT user for Time period (months) as (bond_period)
#
#       CALCULATE monthly_repayment = (((bond_rate/100)/12) * bond_principal)/(1 - (1 + ((bond_rate/100)/12))**(-bond_period))
#       PRINT "Your total monthly repayment will be: R" {monthly_repayment}
#   
# ELSE
#       PRINT "Your choice is invalid." 
# 
# ***** END OF PSEUDOCODE *****

# ***** PYTHON CODE *****

import math

# Display what each calculator does
print("Investment calculator: to calculate your ROI \nBond calculator: to calculate the monthly repayment on your bond \n")

# Prompt user to choose a calculator type
user_input = input("Enter either 'investment' or 'bond' from the menu above to proceed: \n").lower()

# Perform calculation if calculator type is "investment"
if user_input == "investment":
    inv_principal = float(input("\nEnter the principal investment amount (R): \n"))
    inv_rate = float(input("\nEnter the rate of interest (%): \n"))
    inv_period = int(input("\nEnter the total investment period (years): \n"))
    inv_interest_type = input("\nEnter 'simple' or 'compound' to choose your interest type: \n").lower()
    
    # Perform calculation based on whether the interest type chosen is simple or compound
    if inv_interest_type == "simple":
        inv_simple_roi = inv_principal * (1 + ((inv_rate/100) * inv_period))
        print(f"\nYour total ROI after {inv_period} years will be: R{round(inv_simple_roi,2)}")
    
    elif inv_interest_type == "compound":
        inv_compound_roi = inv_principal * math.pow((1 + (inv_rate/100)), inv_period)
        print(f"\nYour total ROI after {inv_period} years will be: R{round(inv_compound_roi,2)}")
    
    else:
        print("\nYour choice is invalid.")

# Perform calculation if calculator type is "bond"
elif user_input == "bond":
    bond_principal = float(input("\nEnter the bond principal amount (R): \n"))
    bond_rate = float(input("\nEnter the rate of interest (%): \n"))
    bond_period = int(input("\nEnter the total repayment period (months): \n"))
    
    monthly_repayment =  (((bond_rate/100)/12) * bond_principal)/(1 - (1 + ((bond_rate/100)/12))**(-bond_period))
    print(f"\nYour total monthly repayment will be: R{round(monthly_repayment,2)}")

# If user has not input any of the valid calculator type inputs, inform user that choice is invalid 
else:
    print("\nYour choice is invalid.")

# ***** END OF CODE *****
