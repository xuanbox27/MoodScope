import SwiftUI
import Charts

struct EmotionTag: View {
    let emotion: EmotionType
    
    var body: some View {
        HStack(spacing: 4) {
            Text(emotion.emoji)
            Text(emotion.rawValue)
        }
        .font(.caption)
        .padding(.horizontal, 10)
        .padding(.vertical, 6)
        .background(Color(hex: emotion.color).opacity(0.2))
        .foregroundColor(Color(hex: emotion.color))
        .cornerRadius(12)
    }
}

struct EmotionTagView: View {
    let emotion: String
    let count: Int
    
    var emotionType: EmotionType? {
        EmotionType(rawValue: emotion)
    }
    
    var body: some View {
        HStack(spacing: 6) {
            if let type = emotionType {
                Text(type.emoji)
                    .font(.title3)
            }
            Text(emotion)
                .font(.subheadline)
            Text("\(count)次")
                .font(.caption)
                .foregroundColor(.secondary)
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 8)
        .background(
            RoundedRectangle(cornerRadius: 20)
                .fill(Color(hex: emotionType?.color ?? "#808080").opacity(0.15))
        )
    }
}

struct SentimentBadge: View {
    let score: Double
    
    var color: Color {
        if score >= 0.6 {
            return .green
        } else if score >= 0.4 {
            return .gray
        } else {
            return .red
        }
    }
    
    var label: String {
        if score >= 0.6 {
            return "积极"
        } else if score >= 0.4 {
            return "中性"
        } else {
            return "消极"
        }
    }
    
    var body: some View {
        HStack(spacing: 4) {
            Circle()
                .fill(color)
                .frame(width: 8, height: 8)
            Text(label)
                .font(.caption)
                .fontWeight(.medium)
            Text(String(format: "%.0f%%", score * 100))
                .font(.caption)
                .foregroundColor(.secondary)
        }
        .padding(.horizontal, 10)
        .padding(.vertical, 6)
        .background(color.opacity(0.15))
        .cornerRadius(16)
    }
}

struct WeeklyStatsView: View {
    let stats: WeeklyStats
    
    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack {
                Text("本周统计")
                    .font(.headline)
                
                Spacer()
                
                Label("\(stats.totalEntries)篇", systemImage: "book.fill")
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            
            HStack(spacing: 20) {
                StatItem(title: "情绪", value: String(format: "%.0f%%", stats.avgSentiment * 100))
                StatItem(title: "运动", value: "\(stats.exerciseCount)次")
                StatItem(title: "时长", value: "\(stats.totalExerciseMinutes)分钟")
            }
            
            if !stats.insight.isEmpty {
                HStack(alignment: .top, spacing: 10) {
                    Image(systemName: "lightbulb.fill")
                        .foregroundColor(.yellow)
                        .font(.callout)
                    
                    Text(stats.insight)
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                }
                .padding()
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(Color.yellow.opacity(0.1))
                .cornerRadius(12)
            }
            
            if !stats.keywords.isEmpty {
                VStack(alignment: .leading, spacing: 8) {
                    Text("高频话题")
                        .font(.caption)
                        .foregroundColor(.secondary)
                    
                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 8) {
                            ForEach(stats.keywords.prefix(8), id: \.self) { keyword in
                                Text(keyword)
                                    .font(.caption)
                                    .padding(.horizontal, 12)
                                    .padding(.vertical, 6)
                                    .background(
                                        Capsule()
                                            .fill(
                                                LinearGradient(
                                                    colors: [.blue.opacity(0.7), .purple.opacity(0.7)],
                                                    startPoint: .leading,
                                                    endPoint: .trailing
                                                )
                                            )
                                    )
                                    .foregroundColor(.white)
                            }
                        }
                    }
                }
            }
        }
        .padding()
        .background(
            RoundedRectangle(cornerRadius: 20)
                .fill(.ultraThinMaterial)
                .shadow(color: .black.opacity(0.05), radius: 10, x: 0, y: 5)
        )
    }
}

struct StatItem: View {
    let title: String
    let value: String
    
    var body: some View {
        VStack(spacing: 4) {
            Text(value)
                .font(.title2)
                .fontWeight(.bold)
                .foregroundColor(.primary)
            
            Text(title)
                .font(.caption)
                .foregroundColor(.secondary)
        }
        .frame(maxWidth: .infinity)
        .padding()
        .background(Color(.systemGray6))
        .cornerRadius(12)
    }
}

struct EmotionChartView: View {
    let emotions: [String: Int]
    
    var sortedEmotions: [(String, Int)] {
        emotions.sorted { $0.value > $1.value }
    }
    
    var maxCount: Int {
        emotions.values.max() ?? 1
    }
    
    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack {
                Text("情绪分布")
                    .font(.headline)
                
                Spacer()
                
                Text("\(emotions.count)种情绪")
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            
            if #available(iOS 16.0, *) {
                Chart(sortedEmotions, id: \.0) { emotion, count in
                    BarMark(
                        x: .value("次数", count),
                        y: .value("情绪", emotion)
                    )
                    .foregroundStyle(
                        LinearGradient(
                            colors: [
                                Color(hex: EmotionType(rawValue: emotion)?.color ?? "#808080"),
                                Color(hex: EmotionType(rawValue: emotion)?.color ?? "#808080").opacity(0.7)
                            ],
                            startPoint: .leading,
                            endPoint: .trailing
                        )
                    )
                    .cornerRadius(8)
                    .annotation(position: .trailing, alignment: .leading) {
                        Text("\(count)")
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                }
                .chartYAxis {
                    AxisMarks(position: .leading) { _ in
                        AxisValueLabel()
                    }
                }
                .chartXAxis {
                    AxisMarks(values: [0, maxCount / 2, maxCount]) { _ in
                        AxisValueLabel()
                    }
                }
                .frame(height: CGFloat(sortedEmotions.count * 40))
            } else {
                ForEach(sortedEmotions, id: \.0) { emotion, count in
                    EmotionBarRow(emotion: emotion, count: count, maxCount: maxCount)
                }
            }
        }
        .padding()
        .background(
            RoundedRectangle(cornerRadius: 20)
                .fill(.ultraThinMaterial)
                .shadow(color: .black.opacity(0.05), radius: 10, x: 0, y: 5)
        )
    }
}

struct EmotionBarRow: View {
    let emotion: String
    let count: Int
    let maxCount: Int
    
    var emotionType: EmotionType? {
        EmotionType(rawValue: emotion)
    }
    
    var body: some View {
        HStack(spacing: 12) {
            if let type = emotionType {
                Text(type.emoji)
                    .font(.title3)
                    .frame(width: 30)
            } else {
                Text("📝")
                    .font(.title3)
                    .frame(width: 30)
            }
            
            Text(emotion)
                .font(.subheadline)
                .frame(width: 60, alignment: .leading)
            
            GeometryReader { geometry in
                ZStack(alignment: .leading) {
                    RoundedRectangle(cornerRadius: 6)
                        .fill(Color.gray.opacity(0.2))
                        .frame(height: 28)
                    
                    RoundedRectangle(cornerRadius: 6)
                        .fill(
                            LinearGradient(
                                colors: [
                                    Color(hex: emotionType?.color ?? "#808080"),
                                    Color(hex: emotionType?.color ?? "#808080").opacity(0.7)
                                ],
                                startPoint: .leading,
                                endPoint: .trailing
                            )
                        )
                        .frame(width: geometry.size.width * CGFloat(count) / CGFloat(maxCount), height: 28)
                }
            }
            .frame(height: 28)
            
            Text("\(count)")
                .font(.subheadline)
                .fontWeight(.medium)
                .foregroundColor(.secondary)
                .frame(width: 30)
        }
    }
}

struct SentimentTrendChart: View {
    let data: [SentimentDataPoint]
    
    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack {
                Text("情绪趋势")
                    .font(.headline)
                
                Spacer()
                
                if !data.isEmpty {
                    let avg = data.map(\.score).reduce(0, +) / Double(data.count)
                    HStack(spacing: 4) {
                        Circle()
                            .fill(avg >= 0.6 ? .green : (avg >= 0.4 ? .gray : .red))
                            .frame(width: 8, height: 8)
                        Text("平均 \(String(format: "%.0f%%", avg * 100))")
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                }
            }
            
            if #available(iOS 16.0, *) {
                Chart(data) { point in
                    LineMark(
                        x: .value("日期", point.date),
                        y: .value("分数", point.score)
                    )
                    .foregroundStyle(
                        LinearGradient(
                            colors: [.blue, .purple],
                            startPoint: .top,
                            endPoint: .bottom
                        )
                    )
                    .interpolationMethod(.catmullRom)
                    .lineStyle(StrokeStyle(lineWidth: 2))
                    
                    AreaMark(
                        x: .value("日期", point.date),
                        y: .value("分数", point.score)
                    )
                    .foregroundStyle(
                        LinearGradient(
                            colors: [.blue.opacity(0.3), .purple.opacity(0.05)],
                            startPoint: .top,
                            endPoint: .bottom
                        )
                    )
                    
                    PointMark(
                        x: .value("日期", point.date),
                        y: .value("分数", point.score)
                    )
                    .foregroundStyle(Color.blue)
                    .symbolSize(point.count > 1 ? 30 : 15)
                }
                .chartXAxis {
                    AxisMarks(values: .stride(by: .day, count: 5)) { _ in
                        AxisValueLabel(format: .dateTime.day().month(.abbreviated))
                    }
                }
                .chartYAxis {
                    AxisMarks(values: [0, 0.25, 0.5, 0.75, 1.0]) { value in
                        AxisValueLabel {
                            if let doubleValue = value.as(Double.self) {
                                Text("\(Int(doubleValue * 100))%")
                                    .font(.caption2)
                                    .foregroundColor(.secondary)
                            }
                        }
                    }
                }
                .chartYScale(domain: 0...1)
                .frame(height: 200)
            } else {
                SimpleLineChart(data: data)
                    .frame(height: 200)
            }
        }
        .padding()
        .background(
            RoundedRectangle(cornerRadius: 20)
                .fill(.ultraThinMaterial)
                .shadow(color: .black.opacity(0.05), radius: 10, x: 0, y: 5)
        )
    }
}

struct SimpleLineChart: View {
    let data: [SentimentDataPoint]
    
    var body: some View {
        GeometryReader { geometry in
            let width = geometry.size.width
            let height = geometry.size.height
            
            if data.count > 1 {
                ZStack {
                    Path { path in
                        let xStep = width / CGFloat(data.count - 1)
                        
                        for (index, point) in data.enumerated() {
                            let x = CGFloat(index) * xStep
                            let y = height - CGFloat(point.score) * height
                            
                            if index == 0 {
                                path.move(to: CGPoint(x: x, y: y))
                            } else {
                                path.addLine(to: CGPoint(x: x, y: y))
                            }
                        }
                    }
                    .stroke(
                        LinearGradient(
                            colors: [.blue, .purple],
                            startPoint: .leading,
                            endPoint: .trailing
                        ),
                        style: StrokeStyle(lineWidth: 2, lineCap: .round, lineJoin: .round)
                    )
                    
                    ForEach(data.indices, id: \.self) { index in
                        let point = data[index]
                        let x = CGFloat(index) * (width / CGFloat(data.count - 1))
                        let y = height - CGFloat(point.score) * height
                        
                        ZStack {
                            Circle()
                                .fill(Color.blue)
                                .frame(width: point.count > 1 ? 8 : 5)
                            
                            Circle()
                                .fill(Color.blue.opacity(0.3))
                                .frame(width: point.count > 1 ? 16 : 10)
                        }
                        .position(x: x, y: y)
                    }
                }
            }
        }
    }
}

extension Color {
    init(hex: String) {
        let hex = hex.trimmingCharacters(in: CharacterSet.alphanumerics.inverted)
        var int: UInt64 = 0
        Scanner(string: hex).scanHexInt64(&int)
        let a, r, g, b: UInt64
        switch hex.count {
        case 3:
            (a, r, g, b) = (255, (int >> 8) * 17, (int >> 4 & 0xF) * 17, (int & 0xF) * 17)
        case 6:
            (a, r, g, b) = (255, int >> 16, int >> 8 & 0xFF, int & 0xFF)
        case 8:
            (a, r, g, b) = (int >> 24, int >> 16 & 0xFF, int >> 8 & 0xFF, int & 0xFF)
        default:
            (a, r, g, b) = (1, 1, 1, 0)
        }
        self.init(
            .sRGB,
            red: Double(r) / 255,
            green: Double(g) / 255,
            blue: Double(b) / 255,
            opacity: Double(a) / 255
        )
    }
}
