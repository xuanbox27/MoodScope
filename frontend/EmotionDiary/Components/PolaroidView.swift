import SwiftUI
import UIKit

struct PolaroidView: View {
    let entry: DiaryEntry
    @State private var isExpanded = false
    @State private var showFullImage = false
    
    private var dateFormatter: DateFormatter {
        let formatter = DateFormatter()
        formatter.dateFormat = "M月d日 EEEE"
        return formatter
    }
    
    var body: some View {
        VStack(spacing: 0) {
            photoSection
            
            infoSection
        }
        .background(Color.white)
        .cornerRadius(20)
        .shadow(color: .black.opacity(0.1), radius: 15, x: 0, y: 8)
        .padding(.horizontal, 16)
        .onTapGesture {
            withAnimation(.spring(response: 0.6, dampingFraction: 0.8)) {
                isExpanded.toggle()
            }
        }
    }
    
    private var photoSection: some View {
        ZStack {
            if let photoPath = entry.photoPath,
               let uiImage = UIImage(contentsOfFile: photoPath) {
                Image(uiImage: uiImage)
                    .resizable()
                    .aspectRatio(contentMode: .fill)
                    .frame(height: isExpanded ? 300 : 200)
                    .clipped()
            } else {
                Rectangle()
                    .fill(
                        LinearGradient(
                            colors: [
                                Color(hex: entry.emotion.color).opacity(0.3),
                                Color(hex: entry.emotion.color).opacity(0.1)
                            ],
                            startPoint: .topLeading,
                            endPoint: .bottomTrailing
                        )
                    )
                    .frame(height: isExpanded ? 300 : 200)
                    .overlay(
                        VStack(spacing: 12) {
                            Text(entry.emotion.emoji)
                                .font(.system(size: 50))
                            
                            Text(entry.emotion.rawValue)
                                .font(.headline)
                                .foregroundColor(Color(hex: entry.emotion.color))
                        }
                    )
            }
            
            VStack {
                HStack {
                    Spacer()
                    emotionBadge
                        .padding(16)
                }
                Spacer()
                if entry.photoPath != nil {
                    bottomGradient
                }
            }
        }
    }
    
    private var emotionBadge: some View {
        VStack(spacing: 4) {
            Text(entry.emotion.emoji)
                .font(.system(size: 32))
                .shadow(color: .black.opacity(0.2), radius: 4, x: 0, y: 2)
            
            Text(entry.emotion.rawValue)
                .font(.caption2)
                .fontWeight(.semibold)
                .padding(.horizontal, 10)
                .padding(.vertical, 4)
                .background(.ultraThinMaterial)
                .cornerRadius(12)
        }
        .padding(10)
        .background(.ultraThinMaterial)
        .cornerRadius(16)
    }
    
    private var bottomGradient: some View {
        VStack {
            Spacer()
            LinearGradient(
                colors: [.clear, .black.opacity(0.3)],
                startPoint: .top,
                endPoint: .bottom
            )
            .frame(height: 60)
        }
    }
    
    private var infoSection: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack {
                VStack(alignment: .leading, spacing: 4) {
                    Text(dateFormatter.string(from: entry.date))
                        .font(.caption)
                        .foregroundColor(.secondary)
                    
                    Text(entry.summary)
                        .font(.body)
                        .fontWeight(.medium)
                        .lineLimit(isExpanded ? nil : 2)
                        .foregroundColor(.primary)
                }
                
                Spacer()
                
                VStack {
                    Text(entry.emotion.emoji)
                        .font(.title)
                    SentimentBadge(score: entry.sentimentScore)
                }
            }
            
            if isExpanded {
                expandedContent
                    .transition(.opacity.combined(with: .move(edge: .top)))
            }
            
            HStack {
                if !entry.keywords.isEmpty {
                    keywordsView
                }
                
                Spacer()
                
                if isExpanded {
                    Text("收起")
                        .font(.caption)
                        .foregroundColor(.secondary)
                        .onTapGesture {
                            withAnimation {
                                isExpanded = false
                            }
                        }
                } else {
                    Text("展开")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
            }
        }
        .padding(16)
        .animation(.spring(), value: isExpanded)
    }
    
    private var expandedContent: some View {
        VStack(alignment: .leading, spacing: 16) {
            Divider()
            
            if !entry.suggestion.isEmpty {
                HStack(alignment: .top, spacing: 10) {
                    Image(systemName: "heart.fill")
                        .foregroundColor(.pink)
                        .font(.callout)
                    
                    Text(entry.suggestion)
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                }
                .padding()
                .background(Color.pink.opacity(0.08))
                .cornerRadius(12)
            }
            
            if !entry.causeAnalysis.isEmpty {
                HStack(alignment: .top, spacing: 10) {
                    Image(systemName: "lightbulb.fill")
                        .foregroundColor(.yellow)
                        .font(.callout)
                    
                    Text(entry.causeAnalysis)
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                }
                .padding()
                .background(Color.yellow.opacity(0.08))
                .cornerRadius(12)
            }
        }
    }
    
    private var keywordsView: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) {
                ForEach(entry.keywords.prefix(4), id: \.self) { keyword in
                    Text(keyword)
                        .font(.caption2)
                        .padding(.horizontal, 10)
                        .padding(.vertical, 5)
                        .background(Color.blue.opacity(0.1))
                        .foregroundColor(.blue)
                        .cornerRadius(10)
                }
            }
        }
    }
}

struct PolaroidCard: View {
    let entry: DiaryEntry
    @State private var showingDetail = false
    @State private var cardOffset: CGSize = .zero
    
    var body: some View {
        Button {
            showingDetail = true
        } label: {
            PolaroidView(entry: entry)
        }
        .buttonStyle(PlainButtonStyle())
        .sheet(isPresented: $showingDetail) {
            DiaryDetailView(entry: entry)
        }
    }
}

struct DiaryDetailView: View {
    let entry: DiaryEntry
    @Environment(\.dismiss) private var dismiss
    @State private var scrollOffset: CGFloat = 0
    
    private var dateFormatter: DateFormatter {
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyy年M月d日 EEEE"
        return formatter
    }
    
    var body: some View {
        NavigationView {
            ScrollView {
                VStack(alignment: .leading, spacing: 24) {
                    headerSection
                    
                    contentSection
                    
                    if !entry.keywords.isEmpty {
                        keywordsSection
                    }
                    
                    if !entry.suggestion.isEmpty {
                        suggestionSection
                    }
                    
                    if !entry.causeAnalysis.isEmpty {
                        causeSection
                    }
                    
                    dateFooter
                }
                .padding()
            }
            .navigationTitle("日记详情")
            .navigationBarTitleDisplayMode(.inline)
            .toolbarBackground(
                LinearGradient(
                    colors: [.pink, .purple],
                    startPoint: .leading,
                    endPoint: .trailing
                ),
                for: .navigationBar
            )
            .toolbarBackground(.visible, for: .navigationBar)
            .toolbarForegroundColor(.white, for: .navigationBar)
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("关闭") {
                        dismiss()
                    }
                    .foregroundColor(.white)
                }
            }
        }
    }
    
    private var headerSection: some View {
        VStack(spacing: 16) {
            if let photoPath = entry.photoPath,
               let uiImage = UIImage(contentsOfFile: photoPath) {
                Image(uiImage: uiImage)
                    .resizable()
                    .aspectRatio(contentMode: .fit)
                    .cornerRadius(20)
                    .shadow(color: .black.opacity(0.15), radius: 15, x: 0, y: 8)
            }
            
            HStack(spacing: 20) {
                VStack(spacing: 8) {
                    Text(entry.emotion.emoji)
                        .font(.system(size: 50))
                    
                    Text(entry.emotion.rawValue)
                        .font(.headline)
                        .foregroundColor(Color(hex: entry.emotion.color))
                }
                .frame(maxWidth: .infinity)
                .padding()
                .background(
                    RoundedRectangle(cornerRadius: 20)
                        .fill(
                            LinearGradient(
                                colors: [
                                    Color(hex: entry.emotion.color).opacity(0.15),
                                    Color(hex: entry.emotion.color).opacity(0.05)
                                ],
                                startPoint: .topLeading,
                                endPoint: .bottomTrailing
                            )
                        )
                )
                
                VStack(alignment: .leading, spacing: 12) {
                    HStack {
                        SentimentBadge(score: entry.sentimentScore)
                        Spacer()
                    }
                    
                    HStack {
                        Image(systemName: "text.alignleft")
                            .foregroundColor(.secondary)
                        Text("\(entry.wordCount) 字")
                            .font(.subheadline)
                            .foregroundColor(.secondary)
                    }
                    
                    HStack {
                        Image(systemName: "tag")
                            .foregroundColor(.secondary)
                        Text("\(entry.keywords.count) 个关键词")
                            .font(.subheadline)
                            .foregroundColor(.secondary)
                    }
                }
                .frame(maxWidth: .infinity)
            }
        }
    }
    
    private var contentSection: some View {
        VStack(alignment: .leading, spacing: 12) {
            Label("日记内容", systemImage: "text.alignleft")
                .font(.headline)
            
            Text(entry.content)
                .font(.body)
                .lineSpacing(8)
                .padding()
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(Color(.systemGray6))
                .cornerRadius(16)
        }
    }
    
    private var keywordsSection: some View {
        VStack(alignment: .leading, spacing: 12) {
            Label("关键词", systemImage: "tag")
                .font(.headline)
            
            FlowLayout(spacing: 10) {
                ForEach(entry.keywords, id: \.self) { keyword in
                    Text(keyword)
                        .font(.subheadline)
                        .padding(.horizontal, 14)
                        .padding(.vertical, 8)
                        .background(
                            Capsule()
                                .fill(
                                    LinearGradient(
                                        colors: [.blue.opacity(0.8), .purple.opacity(0.8)],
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
    
    private var suggestionSection: some View {
        VStack(alignment: .leading, spacing: 12) {
            Label("温暖建议", systemImage: "heart.fill")
                .font(.headline)
                .foregroundColor(.pink)
            
            Text(entry.suggestion)
                .font(.body)
                .italic()
                .padding()
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(
                    RoundedRectangle(cornerRadius: 16)
                        .fill(
                            LinearGradient(
                                colors: [.pink.opacity(0.1), .purple.opacity(0.1)],
                                startPoint: .leading,
                                endPoint: .trailing
                            )
                        )
                )
        }
    }
    
    private var causeSection: some View {
        VStack(alignment: .leading, spacing: 12) {
            Label("情绪洞察", systemImage: "lightbulb.fill")
                .font(.headline)
                .foregroundColor(.yellow)
            
            Text(entry.causeAnalysis)
                .font(.body)
                .padding()
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(Color.yellow.opacity(0.1))
                .cornerRadius(16)
        }
    }
    
    private var dateFooter: some View {
        HStack {
            Spacer()
            Text(dateFormatter.string(from: entry.date))
                .font(.caption)
                .foregroundColor(.secondary)
            Spacer()
        }
        .padding(.top, 20)
    }
}

struct FlowLayout: Layout {
    var spacing: CGFloat = 8
    
    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        let result = FlowResult(in: proposal.width ?? 0, subviews: subviews, spacing: spacing)
        return result.size
    }
    
    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        let result = FlowResult(in: bounds.width, subviews: subviews, spacing: spacing)
        for (index, subview) in subviews.enumerated() {
            subview.place(at: CGPoint(x: bounds.minX + result.positions[index].x, y: bounds.minY + result.positions[index].y), proposal: .unspecified)
        }
    }
    
    struct FlowResult {
        var size: CGSize = .zero
        var positions: [CGPoint] = []
        
        init(in maxWidth: CGFloat, subviews: Subviews, spacing: CGFloat) {
            var x: CGFloat = 0
            var y: CGFloat = 0
            var rowHeight: CGFloat = 0
            
            for subview in subviews {
                let size = subview.sizeThatFits(.unspecified)
                
                if x + size.width > maxWidth && x > 0 {
                    x = 0
                    y += rowHeight + spacing
                    rowHeight = 0
                }
                
                positions.append(CGPoint(x: x, y: y))
                rowHeight = max(rowHeight, size.height)
                x += size.width + spacing
            }
            
            size = CGSize(width: maxWidth, height: y + rowHeight)
        }
    }
}

#Preview {
    PolaroidView(entry: DiaryEntry(
        id: 1,
        content: "今天项目汇报很顺利，团队合作愉快！晚上跑了5公里，感觉整个人都轻松了。",
        photoPath: nil,
        date: Date(),
        emotion: .joy,
        polarity: 1,
        sentimentScore: 0.85,
        keywords: ["项目", "汇报", "团队", "愉快", "跑步"],
        summary: "项目汇报顺利，团队合作愉快",
        causeAnalysis: "你的喜悦来源于'项目顺利'和'运动后的放松感'",
        suggestion: "太棒了！记得把这份快乐分享给在乎的人。继续保持运动的习惯吧！",
        createdAt: Date(),
        updatedAt: Date()
    ))
}
