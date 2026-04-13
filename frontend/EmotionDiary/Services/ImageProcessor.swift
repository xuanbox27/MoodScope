import SwiftUI
import UIKit

class ImageProcessor {
    static let shared = ImageProcessor()
    
    private init() {}
    
    func processPolaroid(image: UIImage) -> UIImage {
        let renderer = UIGraphicsImageRenderer(size: image.size)
        
        return renderer.image { context in
            let rect = CGRect(origin: .zero, size: image.size)
            
            UIColor.white.setFill()
            context.fill(rect)
            
            let padding: CGFloat = 20
            let imageRect = CGRect(
                x: padding,
                y: padding,
                width: image.size.width - padding * 2,
                height: image.size.height - padding * 2 - 60
            )
            
            image.draw(in: imageRect)
            
            let shadowOffset = CGSize(width: 4, height: 4)
            context.cgContext.setShadow(offset: shadowOffset, blur: 10, color: UIColor.black.withAlphaComponent(0.3).cgColor)
            
            UIColor.white.setFill()
            context.fill(CGRect(x: padding - 4, y: padding - 4, width: image.size.width - padding * 2 + 8, height: image.size.height - padding * 2 - 60 + 8))
            
            context.cgContext.setShadow(offset: .zero, blur: 0, color: nil)
            
            let whiteArea = CGRect(
                x: padding,
                y: image.size.height - padding - 60,
                width: image.size.width - padding * 2,
                height: 60
            )
            
            UIColor.white.setFill()
            context.fill(whiteArea)
        }
    }
    
    func addBorderToImage(_ image: UIImage, borderWidth: CGFloat = 20, color: UIColor = .white) -> UIImage {
        let newSize = CGSize(width: image.size.width + borderWidth * 2, height: image.size.height + borderWidth * 2)
        
        let renderer = UIGraphicsImageRenderer(size: newSize)
        
        return renderer.image { context in
            color.setFill()
            context.fill(CGRect(origin: .zero, size: newSize))
            
            let imageRect = CGRect(x: borderWidth, y: borderWidth, width: image.size.width, height: image.size.height)
            image.draw(in: imageRect)
        }
    }
    
    func resizeImage(_ image: UIImage, targetSize: CGSize) -> UIImage {
        let widthRatio = targetSize.width / image.size.width
        let heightRatio = targetSize.height / image.size.height
        let ratio = min(widthRatio, heightRatio)
        
        let newSize = CGSize(width: image.size.width * ratio, height: image.size.height * ratio)
        
        let renderer = UIGraphicsImageRenderer(size: newSize)
        return renderer.image { _ in
            image.draw(in: CGRect(origin: .zero, size: newSize))
        }
    }
    
    func saveImageToTemp(_ image: UIImage) -> URL? {
        let tempDir = FileManager.default.temporaryDirectory
        let fileName = "polaroid_\(Date().timeIntervalSince1970).jpg"
        let fileURL = tempDir.appendingPathComponent(fileName)
        
        guard let data = image.jpegData(compressionQuality: 0.8) else {
            return nil
        }
        
        do {
            try data.write(to: fileURL)
            return fileURL
        } catch {
            print("Error saving image: \(error)")
            return nil
        }
    }
}

extension UIImage {
    var polaroidProcessed: UIImage {
        ImageProcessor.shared.processPolaroid(image: self)
    }
}
