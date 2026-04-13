import SwiftUI

struct ContentView: View {
    @EnvironmentObject var viewModel: DiaryViewModel
    @State private var showingNewEntry = false
    @State private var selectedTab = 0
    @Namespace private var animation
    
    var body: some View {
        TabView(selection: $selectedTab) {
            homeView
                .tabItem {
                    Label("首页", systemImage: "house.fill")
                }
                .tag(0)
            
            statsView
                .tabItem {
                    Label("统计", systemImage: "chart.bar.fill")
                }
                .tag(1)
            
            calendarView
                .tabItem {
                    Label("日历", systemImage: "calendar")
                }
                .tag(2)
            
            profileView
                .tabItem {
                    Label("我的", systemImage: "person.circle.fill")
                }
                .tag(3)
        }
        .tint(.pink)
        .sheet(isPresented: $showingNewEntry) {
            DiaryEditorView { entry in
                viewModel.addEntry(entry)
            }
            .presentationDetents([.large])
            .presentationDragIndicator(.visible)
        }
    }
    
    private var homeView: some View {
        NavigationView {
            GeometryReader { geometry in
                ScrollView {
                    VStack(spacing: 20) {
                        headerSection
                            .padding(.horizontal)
                            .padding(.top, 8)
                        
                        quickActionsSection
                            .padding(.horizontal)
                        
                        if viewModel.entries.isEmpty {
                            emptyStateView
                                .padding(.horizontal, 40)
                        } else {
                            entriesSection
                        }
                    }
                    .padding(.bottom, 20)
                }
                .background(
                    LinearGradient(
                        colors: [Color.pink.opacity(0.05), Color.blue.opacity(0.05)],
                        startPoint: .top,
                        endPoint: .bottom
                    )
                    .ignoresSafeArea()
                )
            }
            .navigationTitle("心情拍立得")
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button {
                        showingNewEntry = true
                    } label: {
                        ZStack {
                            Circle()
                                .fill(
                                    LinearGradient(
                                        colors: [.pink, .purple],
                                        startPoint: .topLeading,
                                        endPoint: .bottomTrailing
                                    )
                                )
                                .frame(width: 44, height: 44)
                            
                            Image(systemName: "plus")
                                .font(.title3)
                                .foregroundColor(.white)
                                .fontWeight(.semibold)
                        }
                    }
                    .shadow(color: .pink.opacity(0.4), radius: 8, x: 0, y: 4)
                }
            }
            .refreshable {
                await viewModel.loadEntries()
            }
        }
    }
    
    private var headerSection: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack {
                VStack(alignment: .leading, spacing: 4) {
                    Text(greetingText)
                        .font(.system(size: 28, weight: .bold))
                        .foregroundColor(.white)
                    
                    Text(dateText)
                        .font(.subheadline)
                        .foregroundColor(.white.opacity(0.9))
                }
                
                Spacer()
                
                if let recentEmotion = viewModel.entries.first?.emotion {
                    VStack {
                        Text(recentEmotion.emoji)
                            .font(.system(size: 40))
                            .shadow(color: .black.opacity(0.2), radius: 4, x: 0, y: 2)
                        
                        Text("今天")
                            .font(.caption2)
                            .foregroundColor(.white.opacity(0.9))
                    }
                }
            }
            
            if let stats = viewModel.weeklyStats {
                HStack(spacing: 24) {
                    StatPill(
                        icon: "book.fill",
                        value: "\(stats.totalEntries)",
                        label: "日记"
                    )
                    StatPill(
                        icon: "heart.fill",
                        value: String(format: "%.1f", stats.avgSentiment),
                        label: "情绪"
                    )
                    StatPill(
                        icon: "flame.fill",
                        value: "\(stats.exerciseCount)",
                        label: "运动"
                    )
                }
            }
        }
        .padding(24)
        .background(
            RoundedRectangle(cornerRadius: 24)
                .fill(
                    LinearGradient(
                        colors: [
                            Color(hex: "#667eea"),
                            Color(hex: "#764ba2")
                        ],
                        startPoint: .topLeading,
                        endPoint: .bottomTrailing
                    )
                )
        )
        .shadow(color: .purple.opacity(0.3), radius: 20, x: 0, y: 10)
    }
    
    private var quickActionsSection: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("快捷操作")
                .font(.headline)
                .foregroundColor(.primary)
            
            HStack(spacing: 12) {
                QuickActionButton(
                    icon: "camera.fill",
                    title: "拍照",
                    gradient: LinearGradient(colors: [.orange, .pink], startPoint: .topLeading, endPoint: .bottomTrailing),
                    action: { showingNewEntry = true }
                )
                
                QuickActionButton(
                    icon: "photo.fill",
                    title: "相册",
                    gradient: LinearGradient(colors: [.blue, .cyan], startPoint: .topLeading, endPoint: .bottomTrailing),
                    action: { showingNewEntry = true }
                )
                
                QuickActionButton(
                    icon: "chart.line.uptrend.xyaxis",
                    title: "统计",
                    gradient: LinearGradient(colors: [.green, .mint], startPoint: .topLeading, endPoint: .bottomTrailing),
                    action: { selectedTab = 1 }
                )
            }
        }
    }
    
    private var emptyStateView: some View {
        VStack(spacing: 24) {
            ZStack {
                Circle()
                    .fill(
                        LinearGradient(
                            colors: [.pink.opacity(0.2), .purple.opacity(0.2)],
                            startPoint: .topLeading,
                            endPoint: .bottomTrailing
                        )
                    )
                    .frame(width: 120, height: 120)
                
                Image(systemName: "book.closed.fill")
                    .font(.system(size: 50))
                    .foregroundStyle(
                        LinearGradient(
                            colors: [.pink, .purple],
                            startPoint: .topLeading,
                            endPoint: .bottomTrailing
                        )
                    )
            }
            .shadow(color: .pink.opacity(0.3), radius: 20, x: 0, y: 10)
            
            VStack(spacing: 8) {
                Text("开启情绪记录之旅")
                    .font(.title2)
                    .fontWeight(.semibold)
                
                Text("记录你的第一篇日记，\n开始了解自己的情绪吧！")
                    .font(.subheadline)
                    .foregroundColor(.secondary)
                    .multilineTextAlignment(.center)
            }
            
            Button {
                showingNewEntry = true
            } label: {
                HStack {
                    Image(systemName: "pencil.and.scribble")
                    Text("写第一篇日记")
                }
                .font(.headline)
                .padding(.horizontal, 32)
                .padding(.vertical, 16)
                .background(
                    LinearGradient(
                        colors: [.pink, .purple],
                        startPoint: .leading,
                        endPoint: .trailing
                    )
                )
                .foregroundColor(.white)
                .cornerRadius(25)
                .shadow(color: .pink.opacity(0.4), radius: 12, x: 0, y: 6)
            }
        }
        .padding(32)
        .background(
            RoundedRectangle(cornerRadius: 24)
                .fill(.ultraThinMaterial)
                .shadow(color: .black.opacity(0.05), radius: 10, x: 0, y: 5)
        )
    }
    
    private var entriesSection: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack {
                Text("最近的日记")
                    .font(.headline)
                
                Spacer()
                
                Text("\(viewModel.entries.count)篇")
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            .padding(.horizontal, 4)
            
            ForEach(Array(viewModel.entries.prefix(5).enumerated()), id: \.element.id) { index, entry in
                PolaroidCard(entry: entry)
                    .opacity(0)
                    .offset(y: 20)
                    .animation(
                        .spring(response: 0.6, dampingFraction: 0.8)
                        .delay(Double(index) * 0.1),
                        value: viewModel.entries
                    )
            }
            
            if viewModel.entries.count > 5 {
                NavigationLink(destination: AllEntriesView(entries: viewModel.entries)) {
                    HStack {
                        Text("查看全部日记")
                            .font(.subheadline)
                        Spacer()
                        Image(systemName: "chevron.right")
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                    .padding()
                    .background(Color(.systemGray6))
                    .cornerRadius(12)
                }
            }
        }
        .padding(.horizontal, 12)
    }
    
    private var statsView: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: 20) {
                    if let stats = viewModel.weeklyStats {
                        weeklyStatsCard(stats)
                    }
                    
                    if !viewModel.trendData.isEmpty {
                        trendChartCard
                    }
                    
                    if !viewModel.emotionDistribution.isEmpty {
                        emotionDistributionCard
                    }
                }
                .padding()
            }
            .background(
                LinearGradient(
                    colors: [Color.blue.opacity(0.03), Color.pink.opacity(0.03)],
                    startPoint: .top,
                    endPoint: .bottom
                )
                .ignoresSafeArea()
            )
            .navigationTitle("数据统计")
            .refreshable {
                await viewModel.loadWeeklyStats()
                await viewModel.loadTrendData()
            }
        }
    }
    
    private func weeklyStatsCard(_ stats: WeeklyStats) -> some View {
        VStack(spacing: 20) {
            HStack {
                Text("本周概况")
                    .font(.title3)
                    .fontWeight(.semibold)
                
                Spacer()
                
                Text("第\(Calendar.current.component(.weekOfYear, from: Date()))周")
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            
            HStack(spacing: 20) {
                StatBox(
                    icon: "book.fill",
                    value: "\(stats.totalEntries)",
                    label: "日记",
                    color: .blue
                )
                StatBox(
                    icon: "heart.fill",
                    value: String(format: "%.0f%%", stats.avgSentiment * 100),
                    label: "情绪",
                    color: .pink
                )
                StatBox(
                    icon: "flame.fill",
                    value: "\(stats.exerciseCount)",
                    label: "运动",
                    color: .orange
                )
            }
            
            if let insight = Optional(stringLiteral: stats.insight) {
                HStack(alignment: .top, spacing: 12) {
                    Image(systemName: "lightbulb.fill")
                        .foregroundColor(.yellow)
                        .font(.title3)
                    
                    Text(insight)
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
                    
                    FlowLayout(spacing: 8) {
                        ForEach(stats.keywords.prefix(6), id: \.self) { keyword in
                            Text(keyword)
                                .font(.caption)
                                .padding(.horizontal, 12)
                                .padding(.vertical, 6)
                                .background(
                                    Capsule()
                                        .fill(
                                            LinearGradient(
                                                colors: [.blue.opacity(0.6), .purple.opacity(0.6)],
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
        .padding(20)
        .background(
            RoundedRectangle(cornerRadius: 20)
                .fill(.ultraThinMaterial)
                .shadow(color: .black.opacity(0.05), radius: 10, x: 0, y: 5)
        )
    }
    
    private var trendChartCard: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text("情绪趋势")
                .font(.title3)
                .fontWeight(.semibold)
            
            if #available(iOS 16.0, *) {
                Chart(viewModel.trendData) { point in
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
                }
                .chartXAxis {
                    AxisMarks(values: .stride(by: .day, count: 5)) { _ in
                        AxisValueLabel(format: .dateTime.day().month(.abbreviated))
                    }
                }
                .chartYAxis {
                    AxisMarks(values: [0, 0.25, 0.5, 0.75, 1.0])
                }
                .frame(height: 200)
            }
        }
        .padding(20)
        .background(
            RoundedRectangle(cornerRadius: 20)
                .fill(.ultraThinMaterial)
                .shadow(color: .black.opacity(0.05), radius: 10, x: 0, y: 5)
        )
    }
    
    private var emotionDistributionCard: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text("情绪分布")
                .font(.title3)
                .fontWeight(.semibold)
            
            if #available(iOS 16.0, *) {
                Chart(Array(viewModel.emotionDistribution.keys), id: \.self) { emotion in
                    BarMark(
                        x: .value("次数", viewModel.emotionDistribution[emotion] ?? 0),
                        y: .value("情绪", emotion)
                    )
                    .foregroundStyle(Color(hex: EmotionType(rawValue: emotion)?.color ?? "#808080"))
                    .cornerRadius(8)
                }
                .frame(height: CGFloat(viewModel.emotionDistribution.count * 40))
            }
        }
        .padding(20)
        .background(
            RoundedRectangle(cornerRadius: 20)
                .fill(.ultraThinMaterial)
                .shadow(color: .black.opacity(0.05), radius: 10, x: 0, y: 5)
        )
    }
    
    private var calendarView: some View {
        NavigationView {
            VStack(spacing: 24) {
                MonthSelectorView(
                    year: $viewModel.selectedYear,
                    month: $viewModel.selectedMonth
                )
                .padding(.horizontal)
                
                if #available(iOS 16.0, *) {
                    EnhancedCalendarHeatmap(
                        days: viewModel.heatmapData,
                        year: viewModel.selectedYear,
                        month: viewModel.selectedMonth
                    )
                } else {
                    SimpleCalendarView(
                        days: viewModel.heatmapData,
                        year: viewModel.selectedYear,
                        month: viewModel.selectedMonth
                    )
                }
                
                legendView
                
                Spacer()
            }
            .padding(.top)
            .background(
                LinearGradient(
                    colors: [Color.pink.opacity(0.03), Color.blue.opacity(0.03)],
                    startPoint: .top,
                    endPoint: .bottom
                )
                .ignoresSafeArea()
            )
            .navigationTitle("日历")
            .onChange(of: viewModel.selectedMonth) { _, _ in
                Task { await viewModel.loadHeatmapData() }
            }
            .onChange(of: viewModel.selectedYear) { _, _ in
                Task { await viewModel.loadHeatmapData() }
            }
        }
    }
    
    private var legendView: some View {
        HStack(spacing: 16) {
            ForEach([
                ("☀️", "喜悦", "#22C55E"),
                ("⛅", "平静", "#808080"),
                ("🌧️", "消极", "#EF4444")
            ], id: \.1) { emoji, label, color in
                HStack(spacing: 4) {
                    Text(emoji)
                    Text(label)
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
            }
        }
        .padding()
        .background(Color(.systemGray6))
        .cornerRadius(12)
        .padding(.horizontal)
    }
    
    private var profileView: some View {
        NavigationView {
            List {
                Section {
                    HStack(spacing: 16) {
                        ZStack {
                            Circle()
                                .fill(
                                    LinearGradient(
                                        colors: [.pink, .purple],
                                        startPoint: .topLeading,
                                        endPoint: .bottomTrailing
                                    )
                                )
                                .frame(width: 60, height: 60)
                            
                            Text("心")
                                .font(.title)
                                .fontWeight(.semibold)
                                .foregroundColor(.white)
                        }
                        
                        VStack(alignment: .leading, spacing: 4) {
                            Text("心情拍立得")
                                .font(.headline)
                            Text("v1.0.0")
                                .font(.caption)
                                .foregroundColor(.secondary)
                        }
                    }
                    .padding(.vertical, 8)
                }
                
                Section("数据统计") {
                    LabeledContent("总日记数", value: "\(viewModel.entries.count)")
                    LabeledContent("本周日记", value: "\(viewModel.weeklyStats?.totalEntries ?? 0)")
                    LabeledContent("运动次数", value: "\(viewModel.weeklyStats?.exerciseCount ?? 0)")
                }
                
                Section("关于") {
                    Link(destination: URL(string: "https://example.com")!) {
                        Label("使用说明", systemImage: "book.fill")
                    }
                    Link(destination: URL(string: "https://example.com")!) {
                        Label("反馈建议", systemImage: "envelope.fill")
                    }
                }
            }
            .navigationTitle("我的")
        }
    }
    
    private var greetingText: String {
        let hour = Calendar.current.component(.hour, from: Date())
        switch hour {
        case 5..<12:
            return "早上好呀"
        case 12..<14:
            return "中午好"
        case 14..<18:
            return "下午好"
        case 18..<22:
            return "晚上好"
        default:
            return "夜深了"
        }
    }
    
    private var dateText: String {
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyy年M月d日 EEEE"
        return formatter.string(from: Date())
    }
}

struct StatPill: View {
    let icon: String
    let value: String
    let label: String
    
    var body: some View {
        VStack(spacing: 4) {
            Image(systemName: icon)
                .font(.callout)
                .foregroundColor(.white.opacity(0.9))
            
            Text(value)
                .font(.title3)
                .fontWeight(.bold)
                .foregroundColor(.white)
            
            Text(label)
                .font(.caption2)
                .foregroundColor(.white.opacity(0.8))
        }
        .frame(maxWidth: .infinity)
        .padding(.vertical, 12)
        .background(Color.white.opacity(0.15))
        .cornerRadius(12)
    }
}

struct QuickActionButton: View {
    let icon: String
    let title: String
    let gradient: LinearGradient
    let action: () -> Void
    
    var body: some View {
        Button(action: action) {
            VStack(spacing: 8) {
                Image(systemName: icon)
                    .font(.title2)
                
                Text(title)
                    .font(.caption)
            }
            .frame(maxWidth: .infinity)
            .padding(.vertical, 16)
            .background(gradient)
            .foregroundColor(.white)
            .cornerRadius(16)
            .shadow(color: .black.opacity(0.1), radius: 4, x: 0, y: 2)
        }
    }
}

struct StatBox: View {
    let icon: String
    let value: String
    let label: String
    let color: Color
    
    var body: some View {
        VStack(spacing: 8) {
            Image(systemName: icon)
                .font(.title2)
                .foregroundColor(color)
            
            Text(value)
                .font(.title2)
                .fontWeight(.bold)
            
            Text(label)
                .font(.caption)
                .foregroundColor(.secondary)
        }
        .frame(maxWidth: .infinity)
        .padding()
        .background(color.opacity(0.1))
        .cornerRadius(16)
    }
}

@available(iOS 16.0, *)
struct EnhancedCalendarHeatmap: View {
    let days: [HeatmapDay]
    let year: Int
    let month: Int
    
    private let columns = Array(repeating: GridItem(.flexible(spacing: 6)), count: 7)
    
    var body: some View {
        VStack(spacing: 12) {
            LazyVGrid(columns: columns, spacing: 6) {
                ForEach(["一", "二", "三", "四", "五", "六", "日"], id: \.self) { day in
                    Text(day)
                        .font(.caption)
                        .foregroundColor(.secondary)
                        .frame(maxWidth: .infinity)
                }
            }
            
            LazyVGrid(columns: columns, spacing: 6) {
                ForEach(days) { day in
                    EnhancedDayCell(day: day)
                }
            }
        }
        .padding(20)
        .background(
            RoundedRectangle(cornerRadius: 20)
                .fill(.ultraThinMaterial)
                .shadow(color: .black.opacity(0.05), radius: 10, x: 0, y: 5)
        )
        .padding(.horizontal)
    }
}

@available(iOS 16.0, *)
struct EnhancedDayCell: View {
    let day: HeatmapDay
    
    var body: some View {
        VStack(spacing: 2) {
            Text("\(Calendar.current.component(.day, from: day.date))")
                .font(.caption2)
                .foregroundColor(day.isEmpty ? .secondary : .white)
            
            if let emotion = day.emotion {
                if let emotionType = EmotionType(rawValue: emotion) {
                    Text(emotionType.emoji)
                        .font(.caption)
                }
            } else {
                Circle()
                    .fill(Color.clear)
                    .frame(width: 24, height: 24)
            }
        }
        .frame(height: 50)
        .frame(maxWidth: .infinity)
        .background(
            RoundedRectangle(cornerRadius: 12)
                .fill(day.isEmpty ? Color.gray.opacity(0.1) : Color(hex: day.color))
        )
        .overlay(
            RoundedRectangle(cornerRadius: 12)
                .stroke(Color.gray.opacity(0.2), lineWidth: day.isEmpty ? 1 : 0)
        )
    }
}

struct AllEntriesView: View {
    let entries: [DiaryEntry]
    @Environment(\.dismiss) private var dismiss
    
    var body: some View {
        NavigationView {
            List(entries) { entry in
                PolaroidCard(entry: entry)
                    .listRowInsets(EdgeInsets())
                    .listRowSeparator(.hidden)
                    .listRowBackground(Color.clear)
            }
            .listStyle(.plain)
            .navigationTitle("全部日记")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("完成") { dismiss() }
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

#Preview {
    ContentView()
        .environmentObject(DiaryViewModel())
}
