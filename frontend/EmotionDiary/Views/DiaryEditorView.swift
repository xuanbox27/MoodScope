import SwiftUI
import PhotosUI

struct DiaryEditorView: View {
    @Environment(\.dismiss) private var dismiss
    @StateObject private var viewModel = DiaryEditorViewModel()
    @State private var content = ""
    @State private var selectedPhoto: UIImage?
    @State private var showingPhotoPicker = false
    @State private var showingCamera = false
    @State private var selectedExerciseType: ExerciseType = .walking
    @State private var exerciseDuration: Int = 30
    @State private var includeExercise = false
    @State private var showAnalysisDetail = false
    
    let onSave: (DiaryEntry) -> Void
    
    var body: some View {
        NavigationView {
            GeometryReader { geometry in
                ScrollView {
                    VStack(spacing: 24) {
                        headerSection
                        
                        photoSection
                            .padding(.horizontal)
                        
                        textEditorSection
                            .padding(.horizontal)
                        
                        exerciseSection
                            .padding(.horizontal)
                        
                        if viewModel.isAnalyzing {
                            analyzingView
                        } else if let result = viewModel.analysisResult {
                            analysisResultView(result)
                                .padding(.horizontal)
                        }
                        
                        Spacer(minLength: 40)
                    }
                    .padding(.top, 20)
                }
                .background(
                    LinearGradient(
                        colors: [
                            Color.pink.opacity(0.03),
                            Color.blue.opacity(0.03)
                        ],
                        startPoint: .top,
                        endPoint: .bottom
                    )
                    .ignoresSafeArea()
                )
            }
            .navigationTitle("新日记")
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
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("取消") {
                        dismiss()
                    }
                    .foregroundColor(.white)
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("保存") {
                        saveDiary()
                    }
                    .fontWeight(.semibold)
                    .foregroundColor(.white)
                    .disabled(content.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || viewModel.isAnalyzing)
                }
            }
            .sheet(isPresented: $showingPhotoPicker) {
                PhotoPicker(selectedImage: $selectedPhoto)
            }
            .alert("错误", isPresented: $viewModel.showError) {
                Button("确定", role: .cancel) {}
            } message: {
                Text(viewModel.errorMessage)
            }
        }
    }
    
    private var headerSection: some View {
        VStack(spacing: 12) {
            Text("记录今天的心情")
                .font(.title2)
                .fontWeight(.bold)
            
            Text("写下你的想法、感受或今天发生的事")
                .font(.subheadline)
                .foregroundColor(.secondary)
        }
    }
    
    private var photoSection: some View {
        VStack(spacing: 16) {
            if let image = selectedPhoto {
                ZStack(alignment: .topTrailing) {
                    Image(uiImage: image)
                        .resizable()
                        .aspectRatio(contentMode: .fill)
                        .frame(height: 220)
                        .clipped()
                        .cornerRadius(20)
                        .shadow(color: .black.opacity(0.15), radius: 10, x: 0, y: 5)
                    
                    Button {
                        withAnimation(.spring()) {
                            selectedPhoto = nil
                        }
                    } label: {
                        ZStack {
                            Circle()
                                .fill(.ultraThinMaterial)
                                .frame(width: 36, height: 36)
                            Image(systemName: "xmark.circle.fill")
                                .foregroundColor(.secondary)
                        }
                    }
                    .padding(12)
                }
            } else {
                HStack(spacing: 16) {
                    Button {
                        withAnimation(.spring()) {
                            showingPhotoPicker = true
                        }
                    } label: {
                        VStack(spacing: 12) {
                            ZStack {
                                Circle()
                                    .fill(
                                        LinearGradient(
                                            colors: [.blue.opacity(0.8), .cyan.opacity(0.8)],
                                            startPoint: .topLeading,
                                            endPoint: .bottomTrailing
                                        )
                                    )
                                    .frame(width: 60, height: 60)
                                
                                Image(systemName: "photo.on.rectangle")
                                    .font(.title2)
                                    .foregroundColor(.white)
                            }
                            
                            Text("相册")
                                .font(.subheadline)
                                .fontWeight(.medium)
                        }
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 24)
                        .background(Color(.systemGray6))
                        .cornerRadius(20)
                    }
                    .foregroundColor(.primary)
                    
                    Button {
                        withAnimation(.spring()) {
                            showingCamera = true
                        }
                    } label: {
                        VStack(spacing: 12) {
                            ZStack {
                                Circle()
                                    .fill(
                                        LinearGradient(
                                            colors: [.orange.opacity(0.8), .pink.opacity(0.8)],
                                            startPoint: .topLeading,
                                            endPoint: .bottomTrailing
                                        )
                                    )
                                    .frame(width: 60, height: 60)
                                
                                Image(systemName: "camera.fill")
                                    .font(.title2)
                                    .foregroundColor(.white)
                            }
                            
                            Text("拍照")
                                .font(.subheadline)
                                .fontWeight(.medium)
                        }
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 24)
                        .background(Color(.systemGray6))
                        .cornerRadius(20)
                    }
                    .foregroundColor(.primary)
                }
            }
        }
    }
    
    private var textEditorSection: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack {
                Text("日记内容")
                    .font(.headline)
                
                Spacer()
                
                Text("\(content.count) 字")
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            
            TextEditor(text: $content)
                .frame(minHeight: 180)
                .padding(12)
                .scrollContentBackground(.hidden)
                .background(Color(.systemGray6))
                .cornerRadius(16)
                .onChange(of: content) { _, newValue in
                    if newValue.count > 15 && !viewModel.isAnalyzing {
                        viewModel.analyze(content: newValue)
                    }
                }
                .overlay(
                    Group {
                        if content.isEmpty {
                            VStack {
                                Text("在这里写下你的想法、感受...")
                                    .foregroundColor(.secondary)
                                    .padding(.horizontal, 16)
                                    .padding(.vertical, 100)
                                Spacer()
                            }
                        }
                    },
                    alignment: .topLeading
                )
            
            if content.count > 0 && content.count <= 15 {
                HStack {
                    Image(systemName: "info.circle")
                        .foregroundColor(.orange)
                    Text("再多写一点可以帮你更好地分析情绪哦")
                        .font(.caption)
                        .foregroundColor(.orange)
                }
            }
        }
    }
    
    private var exerciseSection: some View {
        VStack(alignment: .leading, spacing: 16) {
            Toggle(isOn: $includeExercise) {
                HStack {
                    Image(systemName: "flame.fill")
                        .foregroundColor(.orange)
                    Text("记录运动")
                        .font(.headline)
                }
            }
            .tint(.pink)
            
            if includeExercise {
                VStack(spacing: 20) {
                    HStack {
                        Text("运动类型")
                            .foregroundColor(.secondary)
                        Spacer()
                        
                        Menu {
                            ForEach(ExerciseType.allCases, id: \.self) { type in
                                Button {
                                    selectedExerciseType = type
                                } label: {
                                    Label(type.rawValue, systemImage: type.icon)
                                }
                            }
                        } label: {
                            HStack {
                                Text("\(selectedExerciseType.icon) \(selectedExerciseType.rawValue)")
                                    .font(.subheadline)
                                    .fontWeight(.medium)
                                Image(systemName: "chevron.down")
                                    .font(.caption)
                                    .foregroundColor(.secondary)
                            }
                            .padding(.horizontal, 16)
                            .padding(.vertical, 10)
                            .background(Color(.systemGray6))
                            .cornerRadius(12)
                        }
                    }
                    
                    VStack(alignment: .leading, spacing: 8) {
                        HStack {
                            Text("运动时长")
                                .foregroundColor(.secondary)
                            Spacer()
                            Text("\(exerciseDuration) 分钟")
                                .font(.subheadline)
                                .fontWeight(.medium)
                        }
                        
                        Slider(value: Binding(
                            get: { Double(exerciseDuration) },
                            set: { exerciseDuration = Int($0) }
                        ), in: 5...180, step: 5)
                        .tint(.pink)
                        
                        HStack {
                            Text("5分钟")
                                .font(.caption2)
                                .foregroundColor(.secondary)
                            Spacer()
                            Text("3小时")
                                .font(.caption2)
                                .foregroundColor(.secondary)
                        }
                    }
                    
                    HStack {
                        Image(systemName: "flame.fill")
                            .foregroundColor(.orange)
                        Text("约消耗 \(Int(Double(exerciseDuration) * selectedExerciseType.caloriesPerMinute)) 卡路里")
                            .font(.subheadline)
                            .foregroundColor(.secondary)
                    }
                }
                .padding()
                .background(
                    LinearGradient(
                        colors: [Color.pink.opacity(0.05), Color.orange.opacity(0.05)],
                        startPoint: .leading,
                        endPoint: .trailing
                    )
                )
                .cornerRadius(16)
                .transition(.opacity.combined(with: .move(edge: .top)))
            }
        }
        .padding()
        .background(Color(.systemGray6))
        .cornerRadius(16)
        .padding(.horizontal)
        .animation(.spring(), value: includeExercise)
    }
    
    private var analyzingView: some View {
        VStack(spacing: 16) {
            ProgressView()
                .scaleEffect(1.2)
                .tint(.pink)
            
            Text("正在分析你的情绪...")
                .font(.subheadline)
                .foregroundColor(.secondary)
            
            Text("AI正在理解你的文字...")
                .font(.caption)
                .foregroundColor(.secondary)
        }
        .frame(maxWidth: .infinity)
        .padding(32)
        .background(Color(.systemGray6))
        .cornerRadius(20)
        .padding(.horizontal)
    }
    
    private func analysisResultView(_ result: DiaryEntry) -> some View {
        VStack(alignment: .leading, spacing: 20) {
            HStack {
                Text("情绪分析")
                    .font(.headline)
                
                Spacer()
                
                Button {
                    showAnalysisDetail.toggle()
                } label: {
                    Image(systemName: showAnalysisDetail ? "chevron.up" : "chevron.down")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
            }
            
            HStack(spacing: 16) {
                VStack(spacing: 8) {
                    ZStack {
                        Circle()
                            .fill(
                                LinearGradient(
                                    colors: [
                                        Color(hex: result.emotion.color),
                                        Color(hex: result.emotion.color).opacity(0.7)
                                    ],
                                    startPoint: .topLeading,
                                    endPoint: .bottomTrailing
                                )
                            )
                            .frame(width: 70, height: 70)
                        
                        Text(result.emotion.emoji)
                            .font(.system(size: 32))
                    }
                    .shadow(color: Color(hex: result.emotion.color).opacity(0.4), radius: 10, x: 0, y: 5)
                    
                    Text(result.emotion.rawValue)
                        .font(.subheadline)
                        .fontWeight(.semibold)
                }
                .frame(maxWidth: .infinity)
                
                VStack(alignment: .leading, spacing: 8) {
                    SentimentBadge(score: result.sentimentScore)
                    
                    if !result.keywords.isEmpty {
                        VStack(alignment: .leading, spacing: 6) {
                            Text("关键词")
                                .font(.caption)
                                .foregroundColor(.secondary)
                            
                            FlowLayout(spacing: 6) {
                                ForEach(result.keywords.prefix(4), id: \.self) { keyword in
                                    Text(keyword)
                                        .font(.caption2)
                                        .padding(.horizontal, 10)
                                        .padding(.vertical, 4)
                                        .background(Color.blue.opacity(0.15))
                                        .foregroundColor(.blue)
                                        .cornerRadius(8)
                                }
                            }
                        }
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }
            
            if showAnalysisDetail {
                VStack(alignment: .leading, spacing: 12) {
                    if !result.causeAnalysis.isEmpty {
                        analysisItem(
                            icon: "lightbulb.fill",
                            title: "情绪洞察",
                            content: result.causeAnalysis,
                            color: .yellow
                        )
                    }
                    
                    if !result.suggestion.isEmpty {
                        analysisItem(
                            icon: "heart.fill",
                            title: "温暖建议",
                            content: result.suggestion,
                            color: .pink
                        )
                    }
                }
                .padding()
                .background(Color(.systemGray6))
                .cornerRadius(16)
                .transition(.opacity.combined(with: .move(edge: .top)))
            }
        }
        .padding()
        .background(
            RoundedRectangle(cornerRadius: 20)
                .fill(.ultraThinMaterial)
                .shadow(color: .black.opacity(0.05), radius: 10, x: 0, y: 5)
        )
        .padding(.horizontal)
        .animation(.spring(), value: showAnalysisDetail)
    }
    
    private func analysisItem(icon: String, title: String, content: String, color: Color) -> some View {
        HStack(alignment: .top, spacing: 12) {
            Image(systemName: icon)
                .font(.title3)
                .foregroundColor(color)
            
            VStack(alignment: .leading, spacing: 4) {
                Text(title)
                    .font(.caption)
                    .fontWeight(.semibold)
                    .foregroundColor(color)
                
                Text(content)
                    .font(.subheadline)
                    .foregroundColor(.secondary)
            }
        }
    }
    
    private func saveDiary() {
        var entry = viewModel.analysisResult
        entry?.content = content
        
        if includeExercise {
            let exercise = Exercise(
                id: 0,
                entryId: entry?.id,
                type: selectedExerciseType,
                durationMinutes: exerciseDuration,
                calories: Double(exerciseDuration) * selectedExerciseType.caloriesPerMinute,
                date: Date()
            )
        }
        
        if let entry = entry {
            onSave(entry)
            dismiss()
        }
    }
}

struct PhotoPicker: UIViewControllerRepresentable {
    @Binding var selectedImage: UIImage?
    @Environment(\.dismiss) private var dismiss
    
    func makeUIViewController(context: Context) -> PHPickerViewController {
        var config = PHPickerConfiguration()
        config.filter = .images
        config.selectionLimit = 1
        
        let picker = PHPickerViewController(configuration: config)
        picker.delegate = context.coordinator
        return picker
    }
    
    func updateUIViewController(_ uiViewController: PHPickerViewController, context: Context) {}
    
    func makeCoordinator() -> Coordinator {
        Coordinator(self)
    }
    
    class Coordinator: NSObject, PHPickerViewControllerDelegate {
        let parent: PhotoPicker
        
        init(_ parent: PhotoPicker) {
            self.parent = parent
        }
        
        func picker(_ picker: PHPickerViewController, didFinishPicking results: [PHPickerResult]) {
            guard let result = results.first else {
                parent.dismiss()
                return
            }
            
            result.itemProvider.loadObject(ofClass: UIImage.self) { [weak self] object, error in
                if let image = object as? UIImage {
                    DispatchQueue.main.async {
                        self?.parent.selectedImage = image
                    }
                }
                DispatchQueue.main.async {
                    self?.parent.dismiss()
                }
            }
        }
    }
}

#Preview {
    DiaryEditorView { _ in }
}
