# DYP-L081MTW V3.0 水下測距實驗

解壓縮後，在專案根資料夾開啟 PowerShell。使用 Python 3.10 以上。

## 離線重算（不需接探頭）
    python src/l08.py --analyze data/raw/vertical_30s.csv

## 實機記錄
    python -m pip install -r requirements.txt
    python src/l08.py --port COM6 --seconds 30 --hz 10

COM6 請依裝置管理員修改。模組使用 5 V、共地、TX 接轉接板 RX、RX 接 TX，確認轉接板支援 5 V TTL。115200 8N1，站號 1。按 Ctrl+C 可提早結束。新檔在 logs，頻率是目標值，逾時會降低實際取樣率。程式只讀取暫存器，不修改模組。新版整合原測試的三回波功能，未重做早期單距離及設定探查模式。

## 如何解讀
- 傳送 01 03 01 23 00 06 35 FE，讀取 0x0123 至 0x0128。17 bytes 回覆依序含站號、功能碼、資料長度、三個距離、三個振幅、CRC16。數值為 16 位元大端序，CRC 低位元組先傳。
- time 為電腦接收或逾時後的 Unix 秒數。tx、rx 為十六進位。valid 只代表封包通過檢查。D1～D3 單位 mm，A1～A3 單位 mV。空欄可能為逾時或單筆未查詢。65533（0xFFFD）保留原值，實測伴隨零振幅，原廠確切定義待確認。
- 分析從 rx 重驗 CRC，只計整組查詢。各回波以 50～8000 mm 為有效範圍，振幅統計只含對應有效距離。有效率不代表準確度。不同回波可能來自多重反射。

## data/raw 原始 CSV 索引
以下六份可用 --analyze。80 列的檔案含 50 次整組查詢及 30 次逐一讀取，後者不視為同步資料。
- vertical_30s.csv　垂直朝池底。300 次中 299 次通訊成功，第一回波有效 298 次，中位數 700 mm、2387 mV。人工估距約 840 mm，差約 140 mm，未校正。第二回波 2 筆，第三回波 0 筆。
- plate_20cm.csv、plate_40cm.csv　鋼板位置約 20、40 cm。第一回波距離中位數 260、403 mm。位置為估計值。
- no_plate_unknown_distance.csv　原標為 plate_60cm，事後確認未放鋼板，距離未知。沒有 60 cm 鋼板測試。
- echo_slow.csv　延長取樣、約 2 Hz，未放鋼板。
- water_echo.csv　早期水中朝池底測試。上述三次未取得有效距離，無法單獨判定原因。

以下六份為除錯用，格式不同，請直接查看 CSV。
- check.csv　早期 UART 檢查，供電條件未寫入檔案。
- L081MTW_5V.csv、L081MTW_dry.csv、L081MTW_restart.csv　5 V 水中、乾燥、重啟後的一般 UART 測距。rate 為目標 Hz，delay_ms 為主機等待時間。
- UART_registers.csv、UART_verified.csv　暫存器探查及複查。第一次探查最後一列 55 查詢收到疑似延遲的 Modbus 回覆，不作配對分析。以複查紀錄為準。

僅收錄有保存的原始資料，不補造早期未存檔的測試。程式經離線回放驗證，整理後未重新接機測試。
規格書 https://evelta.com/content/datasheets/DYP-L08-L08B-V3.0.pdf
