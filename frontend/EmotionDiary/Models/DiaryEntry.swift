import Foundation

struct DiaryEntry: Identifiable, Codable {
    let id: Int
    var content: String
    var photoPath: String?
    let date: Date
    var emotion: EmotionType
    var polarity: Int
    var sentimentScore: Double
    var keywords: [String]
    var summary: String
    var causeAnalysis: String
    var suggestion: String
    let createdAt: Date
    var updatedAt: Date
    
    enum CodingKeys: String, CodingKey {
        case id, content, photoPath, date, emotion, polarity, sentimentScore
        case keywords, summary, causeAnalysis, suggestion, createdAt, updatedAt
    }
    
    init(from decoder: Decoder) throws {
        let container = try decoder.container(keyedBy: CodingKeys.self)
        id = try container.decode(Int.self, forKey: .id)
        content = try container.decode(String.self, forKey: .content)
        photoPath = try container.decodeIfPresent(String.self, forKey: .photoPath)
        
        let dateString = try container.decode(String.self, forKey: .date)
        date = DiaryEntry.dateFormatter.date(from: dateString) ?? Date()
        
        emotionString = try container.decode(String.self, forKey: .emotion)
        emotion = EmotionType(rawValue: emotionString) ?? .calm
        
        polarity = try container.decode(Int.self, forKey: .polarity)
        sentimentScore = try container.decode(Double.self, forKey: .sentimentScore)
        
        let keywordsString = try container.decode(String.self, forKey: .keywords)
        keywords = keywordsString.components(separatedBy: ",").filter { !$0.isEmpty }
        
        summary = try container.decode(String.self, forKey: .summary)
        causeAnalysis = try container.decode(String.self, forKey: .causeAnalysis)
        suggestion = try container.decode(String.self, forKey: .suggestion)
        
        let createdString = try container.decode(String.self, forKey: .createdAt)
        createdAt = DiaryEntry.dateFormatter.date(from: createdString) ?? Date()
        
        let updatedString = try container.decode(String.self, forKey: .updatedAt)
        updatedAt = DiaryEntry.dateFormatter.date(from: updatedString) ?? Date()
    }
    
    private var emotionString: String
    static let dateFormatter: DateFormatter = {
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyy-MM-dd"
        return formatter
    }()
}

enum EmotionType: String, Codable, CaseIterable {
    case joy = "喜悦"
    case calm = "平静"
    case anxiety = "焦虑"
    case sad = "低落"
    case angry = "愤怒"
    case tired = "疲惫"
    case grateful = "感恩"
    case excited = "期待"
    
    var color: String {
        switch self {
        case .joy: return "#22C55E"
        case .calm: return "#808080"
        case .anxiety: return "#EF4444"
        case .sad: return "#3B82F6"
        case .angry: return "#F97316"
        case .tired: return "#A855F7"
        case .grateful: return "#EC4899"
        case .excited: return "#EAB308"
        }
    }
    
    var emoji: String {
        switch self {
        case .joy: return "☀️"
        case .calm: return "⛅"
        case .anxiety: return "🌧️"
        case .sad: return "🌧️"
        case .angry: return "⚡"
        case .tired: return "💤"
        case .grateful: return "💖"
        case .excited: return "🎉"
        }
    }
    
    var sentimentLabel: String {
        switch self {
        case .joy, .grateful, .excited: return "积极"
        case .anxiety, .sad, .angry, .tired: return "消极"
        case .calm: return "中性"
        }
    }
}
