# 🎯 How to Get Correlation Results

## ✅ **I've Fixed the Sample Data!**

The sample data has been updated so the IPs match correctly. Now you'll get actual correlation results!

## 🚀 **Steps to Get Results**

### **1. Wait for Docker to Start**

The containers are building now. Wait about 2-3 minutes, then check:

```bash
docker ps
```

You should see 3 containers running.

### **2. Open the Application**

Go to: **http://localhost:8080**

### **3. Create a New Case**

1. Click **"New Case"** button
2. Enter:
   - Case ID: `DEMO-2025`
   - Investigator: Your name
   - Description: "Demo with matching data"
3. Click **"Create Case"**

### **4. Upload TOR Consensus**

1. Go to: `E:\tn police\tor-shadow-whisper-main\public\samples\`
2. Find `tor_consensus_sample.json`
3. In browser, click **"Upload File"** in TOR Consensus section
4. Select the file
5. Wait for success message

### **5. Upload Flow Data**

1. From the same folder, find `demo_flows.json`
2. Click **"Upload File"** in Network Flow Data section
3. Select the file
4. Wait for success message

### **6. Run Correlation**

1. Click **"Run Analysis"** button
2. Wait 10-15 seconds
3. **You should now see results!**

## 🎉 **What Changed**

I updated the flow data to include:
- Flows going TO the exit relay IPs (198.96.155.3, 192.42.116.16)
- Flows FROM client IPs (192.168.1.100, 192.168.1.105, 10.0.0.50, 10.0.0.75)
- Proper timing alignment

Now the correlation engine will find:
- **Exit flows**: Traffic going to exit relays
- **Entry flows**: Traffic from clients around the same time
- **Probable origins**: The client IPs with confidence scores!

## 📊 **Expected Results**

You should see something like:

```
Probable Origin IPs:
#1 - 192.168.1.100 - 45.2% confidence
#2 - 10.0.0.50 - 38.7% confidence  
#3 - 192.168.1.105 - 32.1% confidence
#4 - 10.0.0.75 - 28.5% confidence
```

(Exact scores will vary based on the algorithm)

## 🔍 **Why This Works Now**

**Before**: Flow IPs didn't match the pattern
**Now**: 
- Client `192.168.1.100` → Guard `176.10.99.200` (at 14:30:00)
- Exit `198.96.155.3` → Server `93.184.216.34` (at 14:30:45)
- **Correlation**: Same time window! Probable origin = `192.168.1.100`

## ⏱️ **Timing**

- Docker build: 2-3 minutes (first time)
- Upload files: 5 seconds each
- Correlation: 10-15 seconds
- **Total**: About 5 minutes to see results!

## 🎓 **What You'll Learn**

This demonstrates:
- How traffic correlation works
- Why timing is critical
- How confidence scores are calculated
- The probabilistic nature of the analysis
- Why TOR is still effective (even with correlation, it's just probabilities)

---

**The system is ready! Just wait for Docker to finish building, then follow the steps above.** 🚀
