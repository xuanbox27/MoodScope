import Foundation
import Combine

enum APIError: Error, LocalizedError {
    case invalidURL
    case networkError(Error)
    case decodingError(Error)
    case serverError(Int, String)
    
    var errorDescription: String? {
        switch self {
        case .invalidURL:
            return "无效的URL"
        case .networkError(let error):
            return "网络错误: \(error.localizedDescription)"
        case .decodingError(let error):
            return "数据解析错误: \(error.localizedDescription)"
        case .serverError(let code, let message):
            return "服务器错误 (\(code)): \(message)"
        }
    }
}

struct APIResponse<T: Decodable>: Decodable {
    let success: Bool
    let data: T?
    let error: String?
    let pagination: Pagination?
    
    struct Pagination: Decodable {
        let total: Int
        let limit: Int
        let offset: Int
    }
}

class APIService {
    static let shared = APIService()
    
    private let baseURL = "http://localhost:5000/api"
    private let session: URLSession
    
    private init() {
        let config = URLSessionConfiguration.default
        config.timeoutIntervalForRequest = 30
        config.timeoutIntervalForResource = 60
        self.session = URLSession(configuration: config)
    }
    
    private func request<T: Decodable>(
        endpoint: String,
        method: String = "GET",
        body: Data? = nil
    ) async throws -> T {
        guard let url = URL(string: "\(baseURL)/\(endpoint)") else {
            throw APIError.invalidURL
        }
        
        var request = URLRequest(url: url)
        request.httpMethod = method
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        if let body = body {
            request.httpBody = body
        }
        
        let (data, response) = try await session.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse else {
            throw APIError.networkError(NSError(domain: "Invalid response", code: -1))
        }
        
        guard (200...299).contains(httpResponse.statusCode) else {
            let message = String(data: data, encoding: .utf8) ?? "Unknown error"
            throw APIError.serverError(httpResponse.statusCode, message)
        }
        
        let decoder = JSONDecoder()
        return try decoder.decode(T.self, from: data)
    }
    
    func analyze(content: String) async throws -> DiaryEntry {
        let body = try JSONSerialization.data(withJSONObject: ["content": content])
        let response: APIResponse<DiaryEntry> = try await request(
            endpoint: "analyze",
            method: "POST",
            body: body
        )
        
        guard let data = response.data else {
            throw APIError.serverError(-1, response.error ?? "Unknown error")
        }
        
        return data
    }
    
    func fetchEntries(limit: Int = 30, offset: Int = 0) async throws -> [DiaryEntry] {
        let response: APIResponse<[DiaryEntry]> = try await request(
            endpoint: "entries?limit=\(limit)&offset=\(offset)"
        )
        return response.data ?? []
    }
    
    func fetchEntry(id: Int) async throws -> DiaryEntry {
        let response: APIResponse<DiaryEntry> = try await request(
            endpoint: "entries/\(id)"
        )
        
        guard let data = response.data else {
            throw APIError.serverError(-1, response.error ?? "Entry not found")
        }
        
        return data
    }
    
    func updateEntry(_ entry: DiaryEntry) async throws -> DiaryEntry {
        let encoder = JSONEncoder()
        let body = try encoder.encode(entry)
        
        let response: APIResponse<DiaryEntry> = try await request(
            endpoint: "entries/\(entry.id)",
            method: "PUT",
            body: body
        )
        
        guard let data = response.data else {
            throw APIError.serverError(-1, response.error ?? "Update failed")
        }
        
        return data
    }
    
    func deleteEntry(id: Int) async throws {
        let _: APIResponse<EmptyResponse> = try await request(
            endpoint: "entries/\(id)",
            method: "DELETE"
        )
    }
    
    func fetchWeeklyStats() async throws -> WeeklyStats {
        let response: APIResponse<WeeklyStats> = try await request(
            endpoint: "stats/weekly"
        )
        
        guard let data = response.data else {
            throw APIError.serverError(-1, response.error ?? "Stats not available")
        }
        
        return data
    }
    
    func fetchMonthlyStats(year: Int, month: Int) async throws -> MonthlyStats {
        let response: APIResponse<MonthlyStats> = try await request(
            endpoint: "stats/monthly?year=\(year)&month=\(month)"
        )
        
        guard let data = response.data else {
            throw APIError.serverError(-1, response.error ?? "Stats not available")
        }
        
        return data
    }
    
    func fetchHeatmapData(year: Int, month: Int) async throws -> [HeatmapDay] {
        let response: APIResponse<HeatmapResponse> = try await request(
            endpoint: "stats/heatmap?year=\(year)&month=\(month)"
        )
        
        guard let heatmapResponse = response.data else {
            return []
        }
        
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyy-MM-dd"
        
        return heatmapResponse.days.map { day in
            let date = formatter.date(from: day.date) ?? Date()
            return HeatmapDay(
                date: date,
                emotion: day.emotion,
                score: day.score,
                color: day.color
            )
        }
    }
    
    func fetchTrendData(days: Int = 30) async throws -> [SentimentDataPoint] {
        let response: APIResponse<[TrendDataPoint]> = try await request(
            endpoint: "stats/trend?days=\(days)"
        )
        
        let points = response.data ?? []
        
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyy-MM-dd"
        
        return points.map { point in
            let date = formatter.date(from: point.date) ?? Date()
            return SentimentDataPoint(date: date, score: point.avgScore, count: point.count)
        }
    }
}

private struct EmptyResponse: Decodable {}

private struct HeatmapResponse: Decodable {
    let days: [HeatmapDayData]
    
    struct HeatmapDayData: Decodable {
        let date: String
        let emotion: String?
        let score: Double?
        let color: String
    }
}

private struct TrendDataPoint: Decodable {
    let date: String
    let avgScore: Double
    let count: Int
}
