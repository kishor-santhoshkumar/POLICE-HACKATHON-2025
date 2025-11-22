# 📊 Network Graph & Timeline - Explained

## ❓ **Why Are They Empty?**

The Network Graph and Activity Timeline show **correlation results**, not just uploaded data.

### **They Need:**
1. ✅ A case created
2. ✅ TOR consensus uploaded
3. ✅ Flow data uploaded
4. ✅ **Correlation analysis completed**
5. ✅ **Results with candidates found**

### **Current Status:**

If you see empty states, it means:
- Either correlation hasn't been run yet
- Or correlation found 0 candidates (no pattern to visualize)

## ✅ **How to Make Them Appear**

### **Step 1: Ensure Fresh Start**

I've updated the sample data to produce results. Make sure you're using the NEW data:

```bash
# Check Docker is running
docker ps

# Should show 3 containers
```

### **Step 2: Complete Workflow**

1. **Open**: http://localhost:8080
2. **Create Case**: Click "New Case"
   - Case ID: `TEST-2025`
   - Investigator: Your name
3. **Upload TOR Data**: 
   - File: `public\samples\tor_consensus_sample.json`
4. **Upload Flow Data**: 
   - File: `public\samples\demo_flows.json`
5. **Run Correlation**: Click "Run Analysis"
6. **Wait**: 10-15 seconds for completion
7. **Check Results**: You should see "Probable Origin IPs" list

### **Step 3: Refresh Page**

After correlation completes:
- Press **F5** to refresh
- The graph and timeline should now appear!

## 🎨 **What You'll See**

### **Network Graph:**
- **Green nodes** = Entry/Origin IPs
- **Blue nodes** = Middle relays
- **Orange nodes** = Exit relays
- **Red nodes** = Destinations
- **Lines** = Connections with probability weights

### **Activity Timeline:**
- **Bars** = Correlation events over time
- **Height** = Confidence/activity level
- **Hover** = Time bucket info

## 🔍 **Troubleshooting**

### **Still Empty After Correlation?**

**Check:**
1. Did correlation find any candidates?
   - Look for "Probable Origin IPs" section
   - Should show at least 1-2 IPs with confidence scores

2. Is correlation status "completed"?
   - Not "pending" or "running"

3. Browser console errors?
   - Press F12
   - Check Console tab
   - Should NOT see 404 errors anymore (I fixed the error handling)

### **404 Error is Normal Before Correlation**

The graph endpoint returns 404 until correlation creates results. This is expected behavior:
- ✅ Before correlation: 404 (normal)
- ✅ After correlation with 0 results: 404 (normal)
- ✅ After correlation with results: 200 (graph appears!)

## 📝 **What I Just Fixed**

1. ✅ **Updated sample data** - IPs now match for correlation
2. ✅ **Better error handling** - 404 errors don't show in console
3. ✅ **Helpful empty states** - Clear messages explaining what to do
4. ✅ **Timeline uses correlation data** - Not just raw PCAP data

## 🎯 **Expected Flow**

```
Create Case
    ↓
Upload TOR Data (5 relays loaded)
    ↓
Upload Flow Data (8 flows loaded)
    ↓
Run Correlation
    ↓
Wait 10-15 seconds
    ↓
See Results: 2-4 probable origin IPs
    ↓
Refresh Page (F5)
    ↓
Graph & Timeline Appear! 🎉
```

## 💡 **Key Point**

The graph and timeline are **outputs** of correlation analysis, not inputs. They visualize the **results** of the analysis, showing:
- Which paths were identified
- How confident the system is
- When events occurred

Without correlation results, there's nothing to visualize!

---

**Status**: Components updated with better empty states and error handling. Follow the workflow above to see the visualizations! 🚀
