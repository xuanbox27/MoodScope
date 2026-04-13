import SwiftUI
import Combine

@MainActor
class DiaryViewModel: ObservableObject {
    @Published var entries: [DiaryEntry] = []
    @Published var weeklyStats: WeeklyStats?
    @Published var monthlyStats: MonthlyStats?
    @Published var trendData: [SentimentDataPoint] = []
    @Published var heatmapData: [HeatmapDay] = []
    @Published var emotionDistribution: [String: Int] = [:]
    
    @Published var selectedYear: Int = Calendar.current.component(.year, from: Date())
    @Published var selectedMonth: Int = Calendar.current.component(.month, from: Date())
    
    @Published var isLoading = false
    @Published var errorMessage: String?
    @Published var showError = false
    
    private let apiService = APIService.shared
    
    init() {
        Task {
            await loadEntries()
            await loadWeeklyStats()
            await loadTrendData()
            await loadHeatmapData()
        }
    }
    
    func loadEntries() async {
        isLoading = true
        do {
            let fetchedEntries = try await apiService.fetchEntries(limit: 50)
            withAnimation(.spring()) {
                entries = fetchedEntries
            }
            updateEmotionDistribution()
        } catch {
            showError(message: error.localizedDescription)
        }
        isLoading = false
    }
    
    func addEntry(_ entry: DiaryEntry) {
        withAnimation(.spring(response: 0.6, dampingFraction: 0.8)) {
            entries.insert(entry, at: 0)
        }
        updateEmotionDistribution()
        
        Task {
            await loadWeeklyStats()
        }
    }
    
    func deleteEntry(_ entry: DiaryEntry) {
        Task {
            do {
                try await apiService.deleteEntry(id: entry.id)
                withAnimation {
                    entries.removeAll { $0.id == entry.id }
                }
                updateEmotionDistribution()
            } catch {
                showError(message: error.localizedDescription)
            }
        }
    }
    
    func loadWeeklyStats() async {
        do {
            let stats = try await apiService.fetchWeeklyStats()
            withAnimation {
                weeklyStats = stats
                emotionDistribution = stats.emotions
            }
        } catch {
            showError(message: error.localizedDescription)
        }
    }
    
    func loadMonthlyStats() async {
        do {
            monthlyStats = try await apiService.fetchMonthlyStats(year: selectedYear, month: selectedMonth)
        } catch {
            showError(message: error.localizedDescription)
        }
    }
    
    func loadTrendData() async {
        do {
            trendData = try await apiService.fetchTrendData(days: 30)
        } catch {
            showError(message: error.localizedDescription)
        }
    }
    
    func loadHeatmapData() async {
        do {
            heatmapData = try await apiService.fetchHeatmapData(year: selectedYear, month: selectedMonth)
        } catch {
            showError(message: error.localizedDescription)
        }
    }
    
    private func updateEmotionDistribution() {
        var distribution: [String: Int] = [:]
        for entry in entries {
            distribution[entry.emotion.rawValue, default: 0] += 1
        }
        emotionDistribution = distribution
    }
    
    private func showError(message: String) {
        errorMessage = message
        showError = true
    }
}

@MainActor
class DiaryEditorViewModel: ObservableObject {
    @Published var analysisResult: DiaryEntry?
    @Published var isAnalyzing = false
    @Published var showError = false
    @Published var errorMessage = ""
    
    private let apiService = APIService.shared
    
    func analyze(content: String) {
        guard !content.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { return }
        
        isAnalyzing = true
        
        Task {
            do {
                let entry = try await apiService.analyze(content: content)
                withAnimation(.spring(response: 0.5, dampingFraction: 0.8)) {
                    self.analysisResult = entry
                }
            } catch {
                errorMessage = error.localizedDescription
                showError = true
            }
            isAnalyzing = false
        }
    }
}
