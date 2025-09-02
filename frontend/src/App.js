import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";
import { Button } from "./components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "./components/ui/tabs";
import { Textarea } from "./components/ui/textarea";
import { Input } from "./components/ui/input";
import { Badge } from "./components/ui/badge";
import { Progress } from "./components/ui/progress";
import { Separator } from "./components/ui/separator";
import { ScrollArea } from "./components/ui/scroll-area";
import { toast } from "sonner";
import { Brain, Upload, FileText, Music, Image as ImageIcon, Activity, Zap, Eye, Heart, Clock, MessageSquare } from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [activeTab, setActiveTab] = useState("text");
  const [textInput, setTextInput] = useState("");
  const [imageFile, setImageFile] = useState(null);
  const [audioFile, setAudioFile] = useState(null);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState([]);

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const response = await axios.get(`${API}/history`);
      setHistory(response.data.slice(0, 5)); // Show last 5 analyses
    } catch (error) {
      console.error("Error fetching history:", error);
    }
  };

  const analyzeText = async () => {
    if (!textInput.trim()) {
      toast.error("Please enter some text to analyze");
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/analyze/text`, {
        text: textInput
      });
      setAnalysisResult(response.data);
      toast.success("Text analysis completed!");
      fetchHistory();
    } catch (error) {
      console.error("Error analyzing text:", error);
      toast.error("Failed to analyze text");
    } finally {
      setLoading(false);
    }
  };

  const analyzeImage = async () => {
    if (!imageFile) {
      toast.error("Please select an image to analyze");
      return;
    }

    setLoading(true);
    const formData = new FormData();
    formData.append("file", imageFile);

    try {
      const response = await axios.post(`${API}/analyze/image`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      setAnalysisResult(response.data);
      toast.success("Image analysis completed!");
      fetchHistory();
    } catch (error) {
      console.error("Error analyzing image:", error);
      toast.error("Failed to analyze image");
    } finally {
      setLoading(false);
    }
  };

  const analyzeAudio = async () => {
    if (!audioFile) {
      toast.error("Please select an audio file to analyze");
      return;
    }

    setLoading(true);
    const formData = new FormData();
    formData.append("file", audioFile);

    try {
      const response = await axios.post(`${API}/analyze/audio`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      setAnalysisResult(response.data);
      toast.success("Audio analysis completed!");
      fetchHistory();
    } catch (error) {
      console.error("Error analyzing audio:", error);
      toast.error("Failed to analyze audio");
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 80) return "text-red-600";
    if (score >= 60) return "text-yellow-600";
    if (score >= 40) return "text-blue-600";
    return "text-green-600";
  };

  const getScoreLabel = (score) => {
    if (score >= 80) return "High";
    if (score >= 60) return "Moderate";
    if (score >= 40) return "Low";
    return "Minimal";
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100">
      {/* Hero Section */}
      <div className="relative overflow-hidden">
        <div 
          className="absolute inset-0 bg-cover bg-center bg-no-repeat opacity-10"
          style={{
            backgroundImage: "url('https://images.unsplash.com/photo-1549925245-f20a1bac6454?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDk1Nzl8MHwxfHNlYXJjaHwxfHxicmFpbiUyMG1hcHBpbmd8ZW58MHx8fHwxNzU2ODA2NDU0fDA&ixlib=rb-4.1.0&q=85')"
          }}
        />
        <div className="relative z-10 container mx-auto px-4 py-16">
          <div className="text-center">
            <div className="flex justify-center mb-6">
              <Brain className="h-20 w-20 text-indigo-600" />
            </div>
            <h1 className="text-6xl font-bold text-gray-900 mb-4 tracking-tight">
              Brain Encoding Response Model
            </h1>
            <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto leading-relaxed">
              Advanced AI-powered brain activity simulation that analyzes different forms of input and provides 
              virtual fMRI/EEG-style brain mapping without physical testing
            </p>
            <div className="flex justify-center space-x-4">
              <Badge variant="secondary" className="text-lg px-4 py-2">
                <Activity className="h-4 w-4 mr-2" />
                Neural Analysis
              </Badge>
              <Badge variant="secondary" className="text-lg px-4 py-2">
                <Zap className="h-4 w-4 mr-2" />
                Real-time Processing
              </Badge>
              <Badge variant="secondary" className="text-lg px-4 py-2">
                <Brain className="h-4 w-4 mr-2" />
                Virtual Mapping
              </Badge>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="container mx-auto px-4 py-12 max-w-7xl">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Input Section */}
          <div className="lg:col-span-2">
            <Card className="backdrop-blur-sm bg-white/90 border-0 shadow-xl">
              <CardHeader className="border-b border-gray-100">
                <CardTitle className="text-2xl flex items-center">
                  <Upload className="h-6 w-6 mr-3 text-indigo-600" />
                  Input Analysis
                </CardTitle>
                <CardDescription className="text-lg">
                  Choose your input type and submit for brain encoding analysis
                </CardDescription>
              </CardHeader>
              <CardContent className="p-6">
                <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
                  <TabsList className="grid w-full grid-cols-3 mb-6">
                    <TabsTrigger value="text" className="flex items-center">
                      <FileText className="h-4 w-4 mr-2" />
                      Text
                    </TabsTrigger>
                    <TabsTrigger value="image" className="flex items-center">
                      <ImageIcon className="h-4 w-4 mr-2" />
                      Image
                    </TabsTrigger>
                    <TabsTrigger value="audio" className="flex items-center">
                      <Music className="h-4 w-4 mr-2" />
                      Audio
                    </TabsTrigger>
                  </TabsList>

                  <TabsContent value="text" className="space-y-4">
                    <Textarea
                      placeholder="Enter text to analyze brain response patterns..."
                      value={textInput}
                      onChange={(e) => setTextInput(e.target.value)}
                      className="min-h-32 text-lg"
                    />
                    <Button 
                      onClick={analyzeText} 
                      disabled={loading || !textInput.trim()}
                      className="w-full bg-indigo-600 hover:bg-indigo-700 text-lg py-6"
                    >
                      {loading ? (
                        <>
                          <Activity className="h-5 w-5 mr-2 animate-spin" />
                          Analyzing...
                        </>
                      ) : (
                        <>
                          <Brain className="h-5 w-5 mr-2" />
                          Analyze Text
                        </>
                      )}
                    </Button>
                  </TabsContent>

                  <TabsContent value="image" className="space-y-4">
                    <Input
                      type="file"
                      accept="image/*"
                      onChange={(e) => setImageFile(e.target.files[0])}
                      className="text-lg py-3"
                    />
                    {imageFile && (
                      <div className="text-sm text-gray-600">
                        Selected: {imageFile.name}
                      </div>
                    )}
                    <Button 
                      onClick={analyzeImage} 
                      disabled={loading || !imageFile}
                      className="w-full bg-indigo-600 hover:bg-indigo-700 text-lg py-6"
                    >
                      {loading ? (
                        <>
                          <Activity className="h-5 w-5 mr-2 animate-spin" />
                          Analyzing...
                        </>
                      ) : (
                        <>
                          <Brain className="h-5 w-5 mr-2" />
                          Analyze Image
                        </>
                      )}
                    </Button>
                  </TabsContent>

                  <TabsContent value="audio" className="space-y-4">
                    <Input
                      type="file"
                      accept="audio/*"
                      onChange={(e) => setAudioFile(e.target.files[0])}
                      className="text-lg py-3"
                    />
                    {audioFile && (
                      <div className="text-sm text-gray-600">
                        Selected: {audioFile.name}
                      </div>
                    )}
                    <Button 
                      onClick={analyzeAudio} 
                      disabled={loading || !audioFile}
                      className="w-full bg-indigo-600 hover:bg-indigo-700 text-lg py-6"
                    >
                      {loading ? (
                        <>
                          <Activity className="h-5 w-5 mr-2 animate-spin" />
                          Analyzing...
                        </>
                      ) : (
                        <>
                          <Brain className="h-5 w-5 mr-2" />
                          Analyze Audio
                        </>
                      )}
                    </Button>
                  </TabsContent>
                </Tabs>
              </CardContent>
            </Card>
          </div>

          {/* History Sidebar */}
          <div className="lg:col-span-1">
            <Card className="backdrop-blur-sm bg-white/90 border-0 shadow-xl">
              <CardHeader className="border-b border-gray-100">
                <CardTitle className="flex items-center">
                  <Clock className="h-5 w-5 mr-2 text-indigo-600" />
                  Recent Analyses
                </CardTitle>
              </CardHeader>
              <CardContent className="p-4">
                <ScrollArea className="h-64">
                  {history.length > 0 ? (
                    <div className="space-y-3">
                      {history.map((item, index) => (
                        <div key={index} className="p-3 bg-gray-50 rounded-lg cursor-pointer hover:bg-gray-100 transition-colors">
                          <div className="flex items-center justify-between mb-1">
                            <Badge variant="outline" className="text-xs">
                              {item.input_type}
                            </Badge>
                            <span className="text-xs text-gray-500">
                              {new Date(item.timestamp).toLocaleDateString()}
                            </span>
                          </div>
                          <p className="text-sm text-gray-700 truncate">
                            {item.input_type === 'text' ? 
                              item.analysis?.semantic_meaning?.description?.substring(0, 50) + '...' :
                              `${item.input_type} analysis`
                            }
                          </p>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="text-center text-gray-500 py-8">
                      <Brain className="h-12 w-12 mx-auto mb-2 opacity-50" />
                      <p>No analyses yet</p>
                    </div>
                  )}
                </ScrollArea>
              </CardContent>
            </Card>
          </div>
        </div>

        {/* Results Section */}
        {analysisResult && (
          <div className="mt-8">
            <Card className="backdrop-blur-sm bg-white/90 border-0 shadow-xl">
              <CardHeader className="border-b border-gray-100">
                <CardTitle className="text-2xl flex items-center">
                  <Activity className="h-6 w-6 mr-3 text-indigo-600" />
                  Brain Analysis Results
                </CardTitle>
                <CardDescription className="text-lg">
                  Virtual fMRI/EEG simulation and brain region activation analysis
                </CardDescription>
              </CardHeader>
              <CardContent className="p-6">
                {/* Brain Regions Activated */}
                <div className="mb-8">
                  <h3 className="text-xl font-semibold mb-4 flex items-center">
                    <Brain className="h-5 w-5 mr-2 text-indigo-600" />
                    Primary Brain Regions Activated
                  </h3>
                  <div className="flex flex-wrap gap-2">
                    {analysisResult.brain_regions_activated.map((region, index) => (
                      <Badge key={index} variant="secondary" className="text-sm px-3 py-1">
                        {region}
                      </Badge>
                    ))}
                  </div>
                </div>

                <Separator className="my-8" />

                {/* Detailed Analysis */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
                  <div className="space-y-4">
                    <h3 className="text-xl font-semibold flex items-center">
                      <Eye className="h-5 w-5 mr-2 text-indigo-600" />
                      Visual & Cognitive Analysis
                    </h3>
                    
                    {/* Visual Complexity */}
                    <div className="bg-gray-50 p-4 rounded-lg">
                      <div className="flex justify-between items-center mb-2">
                        <h4 className="font-medium">Visual Complexity</h4>
                        <Badge className={getScoreColor(analysisResult.analysis.visual_complexity?.score || 0)}>
                          {getScoreLabel(analysisResult.analysis.visual_complexity?.score || 0)}
                        </Badge>
                      </div>
                      <Progress value={analysisResult.analysis.visual_complexity?.score || 0} className="mb-2" />
                      <p className="text-sm text-gray-600">
                        {analysisResult.analysis.visual_complexity?.description || 'No description available'}
                      </p>
                    </div>

                    {/* Cognitive Processing */}
                    <div className="bg-gray-50 p-4 rounded-lg">
                      <div className="flex justify-between items-center mb-2">
                        <h4 className="font-medium">Cognitive Processing</h4>
                        <Badge className={getScoreColor(analysisResult.analysis.cognitive_processing?.score || 0)}>
                          {getScoreLabel(analysisResult.analysis.cognitive_processing?.score || 0)}
                        </Badge>
                      </div>
                      <Progress value={analysisResult.analysis.cognitive_processing?.score || 0} className="mb-2" />
                      <p className="text-sm text-gray-600">
                        {analysisResult.analysis.cognitive_processing?.description || 'No description available'}
                      </p>
                    </div>

                    {/* Attention Elements */}
                    <div className="bg-gray-50 p-4 rounded-lg">
                      <div className="flex justify-between items-center mb-2">
                        <h4 className="font-medium">Attention Elements</h4>
                        <Badge className={getScoreColor(analysisResult.analysis.attention_elements?.score || 0)}>
                          {getScoreLabel(analysisResult.analysis.attention_elements?.score || 0)}
                        </Badge>
                      </div>
                      <Progress value={analysisResult.analysis.attention_elements?.score || 0} className="mb-2" />
                      <p className="text-sm text-gray-600">
                        {analysisResult.analysis.attention_elements?.description || 'No description available'}
                      </p>
                    </div>
                  </div>

                  <div className="space-y-4">
                    <h3 className="text-xl font-semibold flex items-center">
                      <Heart className="h-5 w-5 mr-2 text-indigo-600" />
                      Emotional & Memory Analysis
                    </h3>
                    
                    {/* Emotional Content */}
                    <div className="bg-gray-50 p-4 rounded-lg">
                      <div className="flex justify-between items-center mb-2">
                        <h4 className="font-medium">Emotional Content</h4>
                        <Badge className={getScoreColor(analysisResult.analysis.emotional_content?.score || 0)}>
                          {getScoreLabel(analysisResult.analysis.emotional_content?.score || 0)}
                        </Badge>
                      </div>
                      <Progress value={analysisResult.analysis.emotional_content?.score || 0} className="mb-2" />
                      <p className="text-sm text-gray-600">
                        {analysisResult.analysis.emotional_content?.description || 'No description available'}
                      </p>
                      {analysisResult.analysis.emotional_content?.emotions_detected && (
                        <div className="mt-2 flex flex-wrap gap-1">
                          {analysisResult.analysis.emotional_content.emotions_detected.map((emotion, index) => (
                            <Badge key={index} variant="outline" className="text-xs">
                              {emotion}
                            </Badge>
                          ))}
                        </div>
                      )}
                    </div>

                    {/* Memory Associations */}
                    <div className="bg-gray-50 p-4 rounded-lg">
                      <div className="flex justify-between items-center mb-2">
                        <h4 className="font-medium">Memory Associations</h4>
                        <Badge className={getScoreColor(analysisResult.analysis.memory_associations?.score || 0)}>
                          {getScoreLabel(analysisResult.analysis.memory_associations?.score || 0)}
                        </Badge>
                      </div>
                      <Progress value={analysisResult.analysis.memory_associations?.score || 0} className="mb-2" />
                      <p className="text-sm text-gray-600">
                        {analysisResult.analysis.memory_associations?.description || 'No description available'}
                      </p>
                    </div>

                    {/* Semantic Meaning */}
                    <div className="bg-gray-50 p-4 rounded-lg">
                      <div className="flex justify-between items-center mb-2">
                        <h4 className="font-medium">Semantic Meaning</h4>
                        <Badge className={getScoreColor(analysisResult.analysis.semantic_meaning?.score || 0)}>
                          {getScoreLabel(analysisResult.analysis.semantic_meaning?.score || 0)}
                        </Badge>
                      </div>
                      <Progress value={analysisResult.analysis.semantic_meaning?.score || 0} className="mb-2" />
                      <p className="text-sm text-gray-600">
                        {analysisResult.analysis.semantic_meaning?.description || 'No description available'}
                      </p>
                    </div>
                  </div>
                </div>

                <Separator className="my-8" />

                {/* Brain Scan Visualization */}
                <div>
                  <h3 className="text-xl font-semibold mb-4 flex items-center">
                    <Activity className="h-5 w-5 mr-2 text-indigo-600" />
                    Virtual Brain Scan Visualization
                  </h3>
                  <div className="bg-gradient-to-br from-indigo-50 to-blue-50 p-6 rounded-lg">
                    <div className="text-center mb-4">
                      <img 
                        src="https://images.unsplash.com/photo-1709651669999-57741c9bf085?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDk1Nzl8MHwxfHNlYXJjaHwyfHxicmFpbiUyMG1hcHBpbmd8ZW58MHx8fHwxNzU2ODA2NDU0fDA&ixlib=rb-4.1.0&q=85"
                        alt="Brain Visualization"
                        className="w-64 h-64 mx-auto rounded-lg shadow-lg object-cover"
                      />
                    </div>
                    <div className="bg-white p-4 rounded-lg shadow-sm">
                      <pre className="text-sm text-gray-700 whitespace-pre-wrap font-mono">
                        {analysisResult.scan_visualization}
                      </pre>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        )}
      </div>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 py-8">
        <div className="container mx-auto px-4 text-center">
          <p className="text-gray-600">
            Brain Encoding Response Model - Advanced Neural Analysis System
          </p>
          <p className="text-sm text-gray-500 mt-2">
            Virtual brain mapping technology for research and educational purposes
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;