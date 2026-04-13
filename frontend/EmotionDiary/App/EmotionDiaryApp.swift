import SwiftUI

@main
struct EmotionDiaryApp: App {
    @StateObject private var diaryViewModel = DiaryViewModel()
    
    var body: some Scene {
        WindowGroup {
            ContentView()
                .environmentObject(diaryViewModel)
        }
    }
}
