import Foundation

struct Exercise: Identifiable, Codable {
    let id: Int
    var entryId: Int?
    var type: ExerciseType
    var durationMinutes: Int
    var calories: Double?
    let date: Date
    
    enum CodingKeys: String, CodingKey {
        case id, entryId, type, durationMinutes, calories, date
    }
    
    init(from decoder: Decoder) throws {
        let container = try decoder.container(keyedBy: CodingKeys.self)
        id = try container.decode(Int.self, forKey: .id)
        entryId = try container.decodeIfPresent(Int.self, forKey: .entryId)
        
        let typeString = try container.decode(String.self, forKey: .type)
        type = ExerciseType(rawValue: typeString) ?? .other
        
        durationMinutes = try container.decode(Int.self, forKey: .durationMinutes)
        calories = try container.decodeIfPresent(Double.self, forKey: .calories)
        
        let dateString = try container.decode(String.self, forKey: .date)
        date = Exercise.dateFormatter.date(from: dateString) ?? Date()
    }
    
    static let dateFormatter: DateFormatter = {
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyy-MM-dd"
        return formatter
    }()
}

enum ExerciseType: String, Codable, CaseIterable {
    case running = "跑步"
    case walking = "散步"
    case yoga = "瑜伽"
    case swimming = "游泳"
    case cycling = "骑行"
    case gym = "健身"
    case dancing = "舞蹈"
    case other = "其他"
    
    var icon: String {
        switch self {
        case .running: return "🏃"
        case .walking: return "🚶"
        case .yoga: return "🧘"
        case .swimming: return "🏊"
        case .cycling: return "🚴"
        case .gym: return "💪"
        case .dancing: return "💃"
        case .other: return "✨"
        }
    }
    
    var caloriesPerMinute: Double {
        switch self {
        case .running: return 10.0
        case .walking: return 3.5
        case .yoga: return 4.0
        case .swimming: return 8.0
        case .cycling: return 7.0
        case .gym: return 6.0
        case .dancing: return 5.0
        case .other: return 4.0
        }
    }
}
