# Case ID Mismatch Fix

## Problem
The network graph was not appearing because correlation results from one case were being used to fetch graph data for a different case. This happened when:
1. User ran "Run Sample Investigation" (creates new case)
2. Old correlation results existed from a previous case
3. Graph tried to fetch data for the new case but correlation results were for the old case

## Solution
Added case ID tracking to correlation results:

### Changes Made

1. **DataContext** (`src/contexts/DataContext.tsx`)
   - Added `correlationCaseId` to track which case the correlation results belong to
   - Updated `setCorrelationResults` to accept both results and case ID
   - This ensures we always know which case the results are for

2. **CorrelationResults** (`src/components/CorrelationResults.tsx`)
   - Updated to pass the current case ID when setting correlation results
   - Now stores: `setCorrelationResults(results, currentCase)`

3. **NetworkGraph** (`src/components/NetworkGraph.tsx`)
   - Only fetches graph data when `correlationCaseId === currentCase`
   - Clears graph if correlation results don't match current case
   - Shows helpful message when there's a case mismatch

## How It Works Now

1. When correlation completes, results are stored with the case ID
2. NetworkGraph checks if correlation results match the current case
3. If they match → fetch and display graph
4. If they don't match → show message to run analysis for current case
5. User clicks "Run Analysis" → new results for current case → graph appears

## Testing
1. Click "Run Sample Investigation" - creates new demo case
2. Click "Run Analysis" - runs correlation for that case
3. Graph should now appear correctly with the correlation results

The graph will only show when correlation results match the currently selected case.
