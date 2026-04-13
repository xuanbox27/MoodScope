import Foundation

struct WeeklyStats: Codable {
    let period: StatsPeriod
    let emotions: [String: Int]
    let keywords: [String]
    let avgSentiment: Double
    let exerciseCount: Int
    let totalExerciseMinutes: Int
    let insight: String
    
    struct StatsPeriod: Codable {
        let start: String
        let end: String
    }
}

struct MonthlyStats: Codable {
    let year: Int
    let month: Int
    let emotions: [String: Int]
    let avgSentiment: Double
    let totalEntries: Int
    let exerciseCount: Int
    let totalExerciseMinutes: Int
}

struct HeatmapDay: Identifiable {
    let id = UUID()
    let date: Date
    let emotion: String?
    let score: Double?
    let color: String
    
    var isEmpty: Bool {
        emotion == nil
    }
}

struct SentimentDataPoint: Identifiable {
    let id = UUID()
    let date: Date
    let score: Double
    let count: Int
}

struct EmotionTrend {
    let emotion: EmotionType
    let count: Int
    let percentage: Double
}
