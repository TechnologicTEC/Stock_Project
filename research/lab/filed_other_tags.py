"""
The other tags a line is filed under (research/plans/filed-figures-design.md, rule 17; the owner, 24 Dec 2026). A figure other than zero under one of them
leaves the mark, so that a blank in the item may not be read as zero. NO FIGURE COMES FROM ONE. Names alone: nothing here reads or counts.

WHERE THEY COME FROM. Five items have the lists of the check of WS-02 before its first run (research/reviews/ws_02/zero_readings.py on WS-02's branch, at
37e7b80), whole and in its order: the names with CHECKS in them. The rest were found by plain words in SEC's facts (results/filed_zero_tags_search.json) and
settled by what each name means, by the rule of filed-figures-items.md, Section 8, before anything was counted. Section 8 also says what was left off.
"""
from __future__ import annotations

# --- the check's own -----------------------------------------------------------------------------------------------
CHECKS_INVESTMENTS = (
    "AvailableForSaleSecuritiesCurrent", "HeldToMaturitySecuritiesCurrent", "TradingSecuritiesCurrent", "OtherShortTermInvestments",
    "DebtSecuritiesAvailableForSaleExcludingAccruedInterestCurrent", "DebtSecuritiesHeldToMaturityExcludingAccruedInterestAfterAllowanceForCreditLossCurrent",
    "DebtSecuritiesHeldToMaturityAmortizedCostAfterAllowanceForCreditLossCurrent", "EquitySecuritiesFvNiCurrent",
    "AvailableForSaleSecuritiesEquitySecuritiesCurrent", "DebtSecuritiesCurrent", "CertificatesOfDepositAtCarryingValue", "TimeDepositsAtCarryingValue")
CHECKS_LONG_DEBT = (
    "ConvertibleLongTermNotesPayable", "SeniorLongTermNotes", "UnsecuredLongTermDebt", "SecuredLongTermDebt", "LongTermNotesAndLoans", "LongTermNotesPayable",
    "LongTermLineOfCredit", "LongTermLoansPayable", "ConvertibleDebtNoncurrent", "OtherLongTermDebtNoncurrent", "SubordinatedLongTermDebt",
    "JuniorSubordinatedLongTermNotes", "LongTermCommercialPaperNoncurrent")
CHECKS_ALL_DEBT = (                                         # totals that may hold a part due within a year
    "DebtAndCapitalLeaseObligations", "LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities", "NotesPayable", "SeniorNotes",
    "ConvertibleNotesPayable", "DebtInstrumentCarryingAmount", "DebtLongtermAndShorttermCombinedAmount", "LoansPayable", "LineOfCredit", "UnsecuredDebt",
    "SecuredDebt", "OtherLongTermDebt")
CHECKS_MINORITY = ("RedeemableNoncontrollingInterestEquityCarryingAmount", "NonredeemableNoncontrollingInterest", "NoncontrollingInterestInVariableInterestEntity",
                   "OtherMinorityInterests")
CHECKS_CURRENT_DEBT = (                                     # for debt_due_in_a_year and short_term_borrowings alike
    "CommercialPaper", "ShortTermBankLoansAndNotesPayable", "OtherShortTermBorrowings", "NotesPayableCurrent", "LinesOfCreditCurrent",
    "ConvertibleNotesPayableCurrent", "SeniorNotesCurrent", "OtherLongTermDebtCurrent", "SecuredDebtCurrent", "UnsecuredDebtCurrent", "LoansPayableCurrent",
    "NotesAndLoansPayableCurrent", "BankOverdrafts")

# --- more of the same lines, found by the search ---------------------------------------------------------------------
_INVESTMENTS = ("AvailableForSaleSecuritiesShortTermInvestmentsAmortizedCost", "DebtSecuritiesAvailableForSaleAmortizedCostCurrent", "MarketableSecuritiesEquitySecuritiesCurrent",
                "OtherMarketableSecuritiesCurrent", "TradingSecuritiesDebtCurrent", "TradingSecuritiesEquityCurrent")
_LONG_DEBT = ("CommercialPaperNoncurrent", "ConvertibleSubordinatedDebtNoncurrent", "FederalHomeLoanBankAdvancesLongTerm", "LongTermLoansFromBank", "LongTermTransitionBond",
              "LongtermCommercialPaperCurrentAndNoncurrent", "LongtermConstructionLoanCurrentAndNoncurrent", "LongtermPollutionControlBondCurrentAndNoncurrent",
              "NotesPayableRelatedPartiesNoncurrent", "OtherLoansPayableLongTerm", "OtherLongTermNotesPayable")
_ALL_DEBT = ("ConvertibleDebt", "ConvertibleSubordinatedDebt", "JuniorSubordinatedDebentureOwedToUnconsolidatedSubsidiaryTrust", "JuniorSubordinatedNotes", "MediumTermNotes",
             "NonRecourseDebt", "NotesAndLoansPayable", "SubordinatedDebt")
_MINORITY = ("MinorityInterestAmountRepresentedByPreferredStock", "MinorityInterestInJointVentures", "MinorityInterestInLimitedPartnerships", "MinorityInterestInOperatingPartnerships",
             "MinorityInterestInPreferredUnitHolders", "PartnersCapitalAttributableToNoncontrollingInterest", "RedeemableNoncontrollingInterestEquityCommonCarryingAmount",
             "RedeemableNoncontrollingInterestEquityOtherCarryingAmount", "RedeemableNoncontrollingInterestEquityPreferredCarryingAmount",
             "RedeemableNoncontrollingInterestEquityPreferredRedemptionValue", "RedeemableNoncontrollingInterestEquityRedemptionValue",
             "TemporaryEquityCarryingAmountAttributableToNoncontrollingInterest")
_LONG_DEBT_FALLING_DUE = ("ConvertibleDebtCurrent", "ConvertibleSubordinatedDebtCurrent", "LongTermCommercialPaperCurrent")
_CURRENT_DEBT = (*_LONG_DEBT_FALLING_DUE, "FederalHomeLoanBankAdvancesShortTerm", "LoansPayableToBankCurrent", "NotesPayableRelatedPartiesClassifiedCurrent", "NotesPayableToBankCurrent",
                 "OtherNotesPayableCurrent", "ShortTermNonBankLoansAndNotesPayable")
_DUE_IN_A_YEAR = ("LongTermDebtCurrent", "LongTermDebtAndCapitalLeaseObligationsCurrent")                                # the item debt_due_in_a_year's own
_NET_BORROWED = (                                           # raised less repaid: either may be behind it
    "ProceedsFromRepaymentsOfBankOverdrafts", "ProceedsFromRepaymentsOfCommercialPaper", "ProceedsFromRepaymentsOfDebt", "ProceedsFromRepaymentsOfDebtMaturingInMoreThanThreeMonths",
    "ProceedsFromRepaymentsOfLinesOfCredit", "ProceedsFromRepaymentsOfLongTermDebtAndCapitalSecurities", "ProceedsFromRepaymentsOfNotesPayable", "ProceedsFromRepaymentsOfOtherDebt",
    "ProceedsFromRepaymentsOfOtherLongTermDebt", "ProceedsFromRepaymentsOfRelatedPartyDebt", "ProceedsFromRepaymentsOfSecuredDebt", "ProceedsFromRepaymentsOfShortTermDebt",
    "ProceedsFromRepaymentsOfShortTermDebtMaturingInMoreThanThreeMonths", "ProceedsFromRepaymentsOfShortTermDebtMaturingInThreeMonthsOrLess")

# --- the lists -----------------------------------------------------------------------------------------------------------
OTHER_TAGS: dict[str, tuple] = {
    "short_term_investments": CHECKS_INVESTMENTS + _INVESTMENTS,
    "minority_interest": CHECKS_MINORITY + _MINORITY,
    "long_term_debt": CHECKS_LONG_DEBT + CHECKS_ALL_DEBT + _LONG_DEBT + _ALL_DEBT,
    "debt_due_in_a_year": CHECKS_CURRENT_DEBT + _CURRENT_DEBT,
    "short_term_borrowings": CHECKS_CURRENT_DEBT + _CURRENT_DEBT + ("DebtCurrent",),
    "current_debt_all": CHECKS_CURRENT_DEBT + _CURRENT_DEBT + _DUE_IN_A_YEAR + ("ShortTermBorrowings",),
    "long_term_debt_total": CHECKS_LONG_DEBT + CHECKS_ALL_DEBT + _LONG_DEBT + _ALL_DEBT + _DUE_IN_A_YEAR + _LONG_DEBT_FALLING_DUE
                            + ("LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations", "ConvertibleNotesPayableCurrent", "OtherLongTermDebtCurrent", "SecuredDebtCurrent",
                               "SeniorNotesCurrent", "UnsecuredDebtCurrent"),
    "buybacks": ("PaymentsForRepurchaseOfCommonStockForEmployeeTaxWithholdingObligations", "ProceedsFromRepurchaseOfEquity", "StockRepurchasedAndRetiredDuringPeriodValue",
                 "StockRepurchasedDuringPeriodValue", "TreasuryStockValueAcquiredCostMethod", "TreasuryStockValueAcquiredParValueMethod"),
    "dividends_paid": ("CashDividends", "Dividends", "DividendsCash", "DividendsCommonStock", "DividendsCommonStockCash", "DividendsPreferredStock", "DividendsPreferredStockCash",
                       "PaymentsOfCapitalDistribution", "PaymentsOfDividendsPreferredStockAndPreferenceStock", "PaymentsOfOrdinaryDividends",
                       "DistributionMadeToLimitedLiabilityCompanyLLCMemberCashDistributionsDeclared", "DistributionMadeToLimitedLiabilityCompanyLLCMemberCashDistributionsPaid",
                       "DistributionMadeToLimitedPartnerCashDistributionsDeclared", "DistributionMadeToLimitedPartnerCashDistributionsPaid",
                       "DistributionMadeToMemberOrLimitedPartnerCashDistributionsDeclared", "DistributionMadeToMemberOrLimitedPartnerCashDistributionsPaid",
                       "LimitedPartnersCapitalAccountDistributionAmount", "PartnersCapitalAccountDistributions"),
    "shares_sold": ("ProceedsAndExcessTaxBenefitFromSharebasedCompensation", "ProceedsFromIssuanceInitialPublicOffering", "ProceedsFromIssuanceOfCommonLimitedPartnersUnits",
                    "ProceedsFromIssuanceOfCommonStockDividendReinvestmentPlan", "ProceedsFromIssuanceOfConvertiblePreferredStock", "ProceedsFromIssuanceOfPreferredStockAndPreferenceStock",
                    "ProceedsFromIssuanceOfPreferredStockPreferenceStockAndWarrants", "ProceedsFromIssuanceOfRedeemableConvertiblePreferredStock", "ProceedsFromIssuanceOfRedeemablePreferredStock",
                    "ProceedsFromIssuanceOfSharesUnderIncentiveAndShareBasedCompensationPlans", "ProceedsFromIssuanceOfSharesUnderIncentiveAndShareBasedCompensationPlansIncludingStockOptions",
                    "ProceedsFromOtherEquity", "ProceedsFromRepurchaseOfEquity", "ProceedsFromRepurchaseOfRedeemablePreferredStock", "ProceedsFromSaleOfTreasuryStock", "ProceedsFromStockPlans",
                    "ProceedsFromWarrantExercises", "StockIssuedDuringPeriodValueDividendReinvestmentPlan", "StockIssuedDuringPeriodValueEmployeeStockPurchasePlan",
                    "StockIssuedDuringPeriodValueNewIssues", "StockIssuedDuringPeriodValueStockOptionsExercised", "StockIssuedDuringPeriodValueStockOptionsExercisedNetOfTaxBenefitExpense",
                    "TemporaryEquityStockIssuedDuringPeriodValueNewIssues"),
    "debt_raised": ("ProceedsFromBankDebt", "ProceedsFromConstructionLoansPayable", "ProceedsFromConvertibleDebt", "ProceedsFromDebtMaturingInMoreThanThreeMonths",
                    "ProceedsFromFederalHomeLoanBankAdvances", "ProceedsFromFederalHomeLoanBankBorrowings", "ProceedsFromIssuanceOfCommercialPaper", "ProceedsFromIssuanceOfFirstMortgageBond",
                    "ProceedsFromIssuanceOfLongTermDebtAndCapitalSecuritiesNet", "ProceedsFromIssuanceOfMediumTermNotes", "ProceedsFromIssuanceOfOtherLongTermDebt",
                    "ProceedsFromIssuanceOfSecuredDebt", "ProceedsFromIssuanceOfSubordinatedLongTermDebt", "ProceedsFromIssuanceOfUnsecuredDebt", "ProceedsFromLinesOfCredit", "ProceedsFromLoans",
                    "ProceedsFromLongTermLinesOfCredit", "ProceedsFromNotesPayable", "ProceedsFromOtherDebt", "ProceedsFromOtherShortTermDebt", "ProceedsFromRelatedPartyDebt",
                    "ProceedsFromSecuredLinesOfCredit", "ProceedsFromSecuredNotesPayable", "ProceedsFromShortTermDebt", "ProceedsFromShortTermDebtMaturingInMoreThanThreeMonths",
                    "ProceedsFromShortTermDebtMaturingInThreeMonthsOrLess", "ProceedsFromUnsecuredLinesOfCredit", "ProceedsFromUnsecuredNotesPayable") + _NET_BORROWED,
    "debt_repaid": ("EarlyRepaymentOfSeniorDebt", "EarlyRepaymentOfSubordinatedDebt", "PaymentsForFederalHomeLoanBankAdvances", "RepaymentsOfAssumedDebt", "RepaymentsOfBankDebt",
                    "RepaymentsOfCommercialPaper", "RepaymentsOfConstructionLoansPayable", "RepaymentsOfConvertibleDebt", "RepaymentsOfDebtAndCapitalLeaseObligations",
                    "RepaymentsOfDebtMaturingInMoreThanThreeMonths", "RepaymentsOfFederalHomeLoanBankBorrowings", "RepaymentsOfFirstMortgageBond", "RepaymentsOfLinesOfCredit",
                    "RepaymentsOfLongTermDebtAndCapitalSecurities", "RepaymentsOfLongTermLinesOfCredit", "RepaymentsOfLongtermLoansFromVendors", "RepaymentsOfMediumTermNotes",
                    "RepaymentsOfNotesPayable", "RepaymentsOfOtherDebt", "RepaymentsOfOtherLongTermDebt", "RepaymentsOfOtherShortTermDebt", "RepaymentsOfRelatedPartyDebt", "RepaymentsOfSecuredDebt",
                    "RepaymentsOfShortTermDebt", "RepaymentsOfShortTermDebtMaturingInMoreThanThreeMonths", "RepaymentsOfShortTermDebtMaturingInThreeMonthsOrLess",
                    "RepaymentsOfSubordinatedDebt", "RepaymentsOfUnsecuredDebt") + _NET_BORROWED,
    "preferred_stock": ("PreferredStockIncludingAdditionalPaidInCapital", "PreferredStockIncludingAdditionalPaidInCapitalNetOfDiscount", "PreferredStockLiquidationPreferenceValue",
                        "PreferredStockRedemptionAmount", "PreferredStockValueOutstanding", "RedeemablePreferredStock"),
    "goodwill": ("GoodwillGross", "GoodwillNotAllocatedAmount", "IntangibleAssetsNetIncludingGoodwill", "SegmentReportingInformationGoodwill"),
    "inventory": ("EnergyRelatedInventory", "EnergyRelatedInventoryChemicals", "EnergyRelatedInventoryCoal", "EnergyRelatedInventoryGasStoredUnderground",
                  "EnergyRelatedInventoryNaturalGasInStorage", "EnergyRelatedInventoryOtherFossilFuel", "EnergyRelatedInventoryPetroleum", "FIFOInventoryAmount",
                  "InventoriesPropertyHeldForSaleCurrent", "InventoryCrudeOilProductsAndMerchandise", "InventoryFinishedGoods", "InventoryFinishedGoodsAndWorkInProcess",
                  "InventoryFinishedGoodsAndWorkInProcessNetOfReserves", "InventoryFinishedGoodsNetOfReserves", "InventoryForLongTermContractsOrPrograms", "InventoryGross",
                  "InventoryHomesUnderConstruction", "InventoryLandHeldForDevelopmentAndSale", "InventoryLandHeldForSale", "InventoryNetOfAllowancesCustomerAdvancesAndProgressBillings",
                  "InventoryNoncurrent", "InventoryOperativeBuilders", "InventoryPartsAndComponentsNetOfReserves", "InventoryRawMaterials",
                  "InventoryRawMaterialsAndPurchasedPartsNetOfReserves", "InventoryRawMaterialsAndSupplies", "InventoryRawMaterialsAndSuppliesNetOfReserves", "InventoryRawMaterialsNetOfReserves",
                  "InventoryRealEstate", "InventoryRealEstateConstructionInProcess", "InventoryRealEstateHeldForSale", "InventoryRealEstateLandAndLandDevelopmentCosts",
                  "InventorySuppliesNetOfReserves", "InventoryWorkInProcess", "InventoryWorkInProcessAndRawMaterials", "InventoryWorkInProcessAndRawMaterialsNetOfReserves",
                  "InventoryWorkInProcessNetOfReserves", "LIFOInventoryAmount", "OtherInventoriesSpareParts", "OtherInventory", "OtherInventoryCapitalizedCosts", "OtherInventoryInTransit",
                  "OtherInventoryMaterialsSuppliesAndMerchandiseUnderConsignment", "OtherInventoryNetOfReserves", "OtherInventoryNoncurrent", "OtherInventoryPurchasedGoods",
                  "OtherInventorySupplies", "PublicUtilitiesInventory", "RetailRelatedInventoryMerchandise", "WeightedAverageCostInventoryAmount"),
    "research_and_development": ("ResearchAndDevelopmentAssetAcquiredOtherThanThroughBusinessCombinationWrittenOff", "ResearchAndDevelopmentExpenseSoftwareExcludingAcquiredInProcessCost",
                                 "ResearchAndDevelopmentInProcess"),
}

# Two marks made from two figures of one day, as the check made them: {item: (its label, the first tag, the others, how the two must stand)}. Each of the
# others is held to the first by itself. "apart": they differ. "above": the first is the larger.
OF_TWO_FIGURES: dict[str, tuple] = {
    "minority_interest": ("the group's equity beside the parent's", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", ("StockholdersEquity",), "apart"),
    "short_term_investments": ("cash with short-term investments beside cash", "CashCashEquivalentsAndShortTermInvestments",
                               ("CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"), "above"),
}
